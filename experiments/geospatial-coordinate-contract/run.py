import json, math, subprocess, tempfile, sys, sqlite3
from pathlib import Path
from osgeo import osr,ogr,gdal
osr.UseExceptions(); ogr.UseExceptions(); gdal.UseExceptions()

def crs(code,traditional=False):
    s=osr.SpatialReference()
    s.ImportFromEPSG(code)
    if traditional:s.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    return s

authority=crs(4326); lonlat=crs(4326,True); merc=crs(3857,True); equal=crs(6933,True)
mapped=osr.CoordinateTransformation(lonlat,merc)
raw=osr.CoordinateTransformation(authority,merc)
intended=mapped.TransformPoint(20,50)[:2]
swapped=raw.TransformPoint(20,50)[:2]
correct_authority=raw.TransformPoint(50,20)[:2]
assert math.dist(intended,correct_authority)<1e-5 and math.dist(intended,swapped)>1e6
def rect_area(y,target):
    poly=ogr.CreateGeometryFromWkt(f"POLYGON((0 {y},1 {y},1 {y+1},0 {y+1},0 {y}))")
    poly.AssignSpatialReference(lonlat)
    assert poly.TransformTo(target)==0
    return poly.GetArea()
areas=[]
for latitude in (0,60):
    ma=rect_area(latitude,merc);ea=rect_area(latitude,equal)
    areas.append({"latitude":latitude,"webmercator_m2":ma,"equal_area_m2":ea,"ratio":ma/ea})
assert areas[0]["ratio"] < 1.1 and areas[1]["ratio"] > 3.9

with tempfile.TemporaryDirectory() as d:
    f=Path(d)/"line.json";o=Path(d)/"out.json"
    f.write_text(json.dumps({"type":"FeatureCollection","features":[{"type":"Feature","properties":{},
      "geometry":{"type":"LineString","coordinates":[[179,10],[-179,10]]}}]}))
    subprocess.run(["ogr2ogr","-f","GeoJSON","-wrapdateline","-t_srs","EPSG:4326","-lco","RFC7946=YES",str(o),str(f)],check=True,capture_output=True,text=True)
    g=json.loads(o.read_text())["features"][0]["geometry"]
    assert g["type"]=="MultiLineString" and len(g["coordinates"])==2
    def projected_length(points):
        projected=[mapped.TransformPoint(x,y)[:2] for x,y in points]
        return sum(math.dist(a,b) for a,b in zip(projected,projected[1:]))
    unwrapped=projected_length([[179,10],[-179,10]])
    split=sum(projected_length(c) for c in g["coordinates"])
    assert abs(unwrapped/split-179)<1e-6

wrapped_bbox=[179,10,-179,10]
def wrapped_contains_lon(lon,west,east):
    return west<=lon<=east if west<=east else (lon>=west or lon<=east)
bbox_probe={str(x):wrapped_contains_lon(x,wrapped_bbox[0],wrapped_bbox[2]) for x in (-179.5,0,179.5)}
assert bbox_probe=={"-179.5":True,"0":False,"179.5":True}
raster=gdal.GetDriverByName("MEM").Create("",4,4,1,gdal.GDT_Byte)
raster.SetGeoTransform([100,10,2,200,1,-10])
cropped=gdal.Translate("",raster,format="MEM",srcWin=[1,1,2,2])
raster_world=gdal.ApplyGeoTransform(raster.GetGeoTransform(),1.5,1.5)
cropped_world=gdal.ApplyGeoTransform(cropped.GetGeoTransform(),.5,.5)
recovered=gdal.ApplyGeoTransform(gdal.InvGeoTransform(cropped.GetGeoTransform()),*raster_world)
corner=gdal.ApplyGeoTransform(cropped.GetGeoTransform(),0,0)
assert math.dist(raster_world,cropped_world)<1e-9 and math.dist(recovered,[.5,.5])<1e-9
assert math.dist(corner,cropped_world)>1
edge=[(0,0),(-2,1),(-3,2),(0,3),(-3,4),(3,5),(3,6),(3,7),(2,8),(-1,9),(0,10)]
def from_polygon(points):
    ring=ogr.Geometry(ogr.wkbLinearRing)
    for x,y in points+[points[0]]:ring.AddPoint_2D(x,y)
    geom=ogr.Geometry(ogr.wkbPolygon);geom.AddGeometry(ring);return geom
def coverage(boundary):
    return from_polygon([(-8,0)]+boundary+[(-8,10)]),from_polygon(boundary[::-1]+[(8,0),(8,10)])
left,right=coverage(edge);orig=left.Union(right)
def compare(l,r):
    u=l.Union(r)
    return {"valid":l.IsValid() and r.IsValid(),"overlap":l.Intersection(r).GetArea(),
            "missing":orig.Difference(u).GetArea(),"extra":u.Difference(orig).GetArea(),"left_area":l.GetArea()}
independent=compare(left.SimplifyPreserveTopology(1),right.SimplifyPreserveTopology(1))
assert independent["valid"] and independent["overlap"]>.1 and independent["missing"]>.1
line=ogr.Geometry(ogr.wkbLineString)
for x,y in edge:line.AddPoint_2D(x,y)
shared_edge=[tuple(p[:2]) for p in line.Simplify(1).GetPoints()]
shared=compare(*coverage(shared_edge))
assert shared["valid"] and shared["overlap"]==shared["missing"]==shared["extra"]==0
assert shared["left_area"]!=left.GetArea()
with sqlite3.connect(":memory:") as c:
    c.execute("CREATE VIRTUAL TABLE boxes USING rtree(id,minx,maxx,miny,maxy)")
    c.execute("INSERT INTO boxes VALUES(1,.1,.3,.2,.4)")
    rounded_box=c.execute("SELECT minx,maxx,miny,maxy FROM boxes").fetchone()
    contained=[i[0] for i in c.execute("SELECT id FROM boxes WHERE minx>=.1 AND maxx<=.3 AND miny>=.2 AND maxy<=.4")]
    overlap=[i[0] for i in c.execute("SELECT id FROM boxes WHERE minx<=.3 AND maxx>=.1 AND miny<=.4 AND maxy>=.2")]
    assert contained==[] and overlap==[1]
    c.execute("INSERT INTO boxes VALUES(2,0,10,0,10)")
    candidates=[i[0] for i in c.execute("SELECT id FROM boxes WHERE minx<=9 AND maxx>=9 AND miny<=9 AND maxy>=9")]
    triangle=ogr.CreateGeometryFromWkt("POLYGON((0 0, 10 0, 0 10, 0 0))")
    exact=triangle.Intersects(ogr.CreateGeometryFromWkt("POINT(9 9)"))
    boundary=ogr.CreateGeometryFromWkt("POINT(5 5)")
    assert candidates==[2] and not exact and triangle.Intersects(boundary) and not triangle.Contains(boundary)
result={"gdal":gdal.VersionInfo("--version"),"authority_axis_mapping":authority.GetDataAxisToSRSAxisMapping(),
        "traditional_axis_mapping":lonlat.GetDataAxisToSRSAxisMapping(),
        "input_lon_lat":[20,50],"intended_webmercator_xy":list(intended),
        "swapped_still_valid_xy":list(swapped),"coordinate_separation_m":math.dist(intended,swapped),
        "comparison_rectangles":areas,"dateline_output_geometry":g,
        "dateline_projected_unsplit_m":unwrapped,"dateline_projected_split_m":split,
        "wrapped_bbox":wrapped_bbox,"wrapped_bbox_probe":bbox_probe,
        "raster":{"source_transform":raster.GetGeoTransform(),"cropped_transform":cropped.GetGeoTransform(),
             "source_pixel_center_world":raster_world,"cropped_pixel_center_world":cropped_world,
             "cropped_pixel_corner_world":corner,"inverse_pixel":recovered},
        "shared_boundary":{"initial_vertices":len(edge),"simplified_vertices":len(shared_edge),
             "original_left_area":left.GetArea(),"independent":independent,"shared":shared},
        "spatial_index":{"sqlite":sqlite3.sqlite_version,"rounded_box":rounded_box,"contained":contained,
                         "overlap":overlap,"point_candidates":candidates,"point_exact_intersection":bool(exact),
                         "boundary_intersects":bool(triangle.Intersects(boundary)),"boundary_contains":bool(triangle.Contains(boundary))}}
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("results.json")
out.write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
