import json, math, subprocess, tempfile, sys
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
result={"gdal":gdal.VersionInfo("--version"),"authority_axis_mapping":authority.GetDataAxisToSRSAxisMapping(),
        "traditional_axis_mapping":lonlat.GetDataAxisToSRSAxisMapping(),
        "input_lon_lat":[20,50],"intended_webmercator_xy":list(intended),
        "swapped_still_valid_xy":list(swapped),"coordinate_separation_m":math.dist(intended,swapped),
        "comparison_rectangles":areas,"dateline_output_geometry":g,
        "dateline_projected_unsplit_m":unwrapped,"dateline_projected_split_m":split,
        "wrapped_bbox":wrapped_bbox,"wrapped_bbox_probe":bbox_probe}
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("results.json")
out.write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
