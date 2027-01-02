import io,tarfile,tempfile,json,subprocess,os,hashlib,sys
from pathlib import Path

def write_tar(path,name,platform=None,deps=None,marker=None):
    data={"name":name,"version":"1.0.0","private":True}
    if platform:data["os"]=[platform]
    if deps:data["dependencies"]=deps
    if marker:data["description"]=marker
    raw=json.dumps(data,separators=(",",":")).encode()
    with tarfile.open(path,"w:gz") as tar:
        info=tarfile.TarInfo("package/package.json");info.size=len(raw);info.mode=0o644
        tar.addfile(info,io.BytesIO(raw))
with tempfile.TemporaryDirectory() as folder:
    p=Path(folder)
    # All packages are original package.json metadata only; no runnable module/script or external source.
    write_tar(p/"common.tgz","local-common")
    write_tar(p/"parent.tgz","local-parent",deps={"local-common":"file:"+str(p/"common.tgz")})
    write_tar(p/"linux.tgz","local-linux","linux")
    write_tar(p/"mac.tgz","local-mac","darwin")
    manifest={"name":"synthetic-lock-demo","version":"1.0.0","private":True,
              "dependencies":{"local-parent":"file:./parent.tgz"},
              "optionalDependencies":{"local-linux":"file:./linux.tgz","local-mac":"file:./mac.tgz"}}
    (p/"package.json").write_text(json.dumps(manifest))
    (p/"user.npmrc").touch();(p/"global.npmrc").touch()
    env={**os.environ,"NPM_CONFIG_USERCONFIG":str(p/"user.npmrc"),"NPM_CONFIG_GLOBALCONFIG":str(p/"global.npmrc")}
    # --offline mandatory; all inputs newly generated locally; ignore scripts and disable audit/fund network.
    def npm(*args,expected=True,clean_cache=False):
        r=subprocess.run(["npm",*args,"--offline","--ignore-scripts","--no-audit","--no-fund","--cache",str(p/("fresh-cache" if clean_cache else "cache"))],
                         cwd=p,env=env,capture_output=True,text=True,timeout=30)
        if expected and r.returncode:raise AssertionError(r.stdout+r.stderr)
        return r
    npm("install","--package-lock-only")
    lock_bytes=(p/"package-lock.json").read_bytes();lock=json.loads(lock_bytes)
    locked=sorted(k for k in lock["packages"] if k)
    assert locked==["node_modules/local-common","node_modules/local-linux","node_modules/local-mac","node_modules/local-parent"]
    assert all(lock["packages"][k].get("integrity","").startswith("sha512-") for k in locked)
    def names():return sorted(k.name for k in (p/"node_modules").iterdir() if k.name.startswith("local-"))
    npm("ci","--os=linux")
    linux=names()
    npm("ci","--os=darwin")
    mac=names()
    npm("ci","--os=linux","--omit=optional")
    omitted=names()
    assert linux==["local-common","local-linux","local-parent"] and mac==["local-common","local-mac","local-parent"]
    assert omitted==["local-common","local-parent"]
    # Exact read-only resolution of metadata only, not importing/running any package.
    phantom=subprocess.run(["node","-e","console.log(require.resolve('local-common/package.json'))"],cwd=p,
                           capture_output=True,text=True,check=True)
    assert Path(phantom.stdout.strip()).is_file() and "local-common" not in manifest["dependencies"]
    assert (p/"package-lock.json").read_bytes()==lock_bytes
    # Same package name/version, changed artifact bytes; separate cold cache to remove warm old artifact.
    original_common=(p/"common.tgz").read_bytes()
    write_tar(p/"common.tgz","local-common",marker="edited source under same version")
    warm=npm("ci","--os=linux",expected=False)
    assert warm.returncode==0 and "description" not in json.loads((p/"node_modules/local-common/package.json").read_text())
    integrity=npm("ci","--os=linux",expected=False,clean_cache=True)
    assert integrity.returncode and "EINTEGRITY" in integrity.stderr and (p/"package-lock.json").read_bytes()==lock_bytes
    (p/"common.tgz").write_bytes(original_common)
    npm("ci","--os=linux","--omit=optional")
    assert names()==omitted
    # Stale lock: add a newly declared direct dependency from a local tar, never refresh lock.
    write_tar(p/"new.tgz","local-new")
    manifest["dependencies"]["local-new"]="file:./new.tgz"
    (p/"package.json").write_text(json.dumps(manifest))
    stale=npm("ci","--os=linux",expected=False)
    assert stale.returncode and "in sync" in stale.stderr and (p/"package-lock.json").read_bytes()==lock_bytes
    result={"npm":subprocess.check_output(["npm","--version"],text=True).strip(),"locked_packages":locked,
            "all_locked_tarballs_have_integrity":True,"simulated_linux_installed":linux,
            "simulated_darwin_installed":mac,"simulated_linux_omit_optional":omitted,
            "same_lock_bytes":True,"root_resolves_undeclared_transitive_metadata":True,"same_version_mutated_tarball_rejected_cold_cache":True,"warm_integrity_cache_reused_original":True,"stale_manifest_rejected":True,"existing_tree_retained_on_failed_ci":names()==omitted}
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("results.json")
out.write_text(json.dumps(result,indent=2)+"\n"); print(json.dumps(result,indent=2))
