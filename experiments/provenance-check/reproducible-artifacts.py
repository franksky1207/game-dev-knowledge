#!/usr/bin/env python3
"""Synthetic local source and archives; no publication/production or external dependencies."""
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import stat
import subprocess
import tempfile
import time
import warnings
import zipapp
import zipfile
import zlib

FIXED = 1700000000
FILES = {'__main__.py': b'print("example")\n', 'data/alpha.txt': b'alpha\n',
         'data/zeta.txt': b'zeta\n'}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def create_tree(root, delta, reverse):
    names = sorted(FILES, reverse=reverse)
    for name in names:
        p = root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(FILES[name])
    for p in sorted(root.rglob('*')):
        p.chmod(0o755 if p.is_dir() else 0o644)
        os.utime(p, (FIXED + delta, FIXED + delta))
    return names

def raw(root, names, normalized=False):
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name in sorted(names) if normalized else names:
            if normalized:
                info = zipfile.ZipInfo(name, date_time=time.gmtime(FIXED)[:6])
                info.create_system = 3
                info.external_attr = (stat.S_IFREG | 0o644) << 16
                z.writestr(info, (root / name).read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
            else:
                z.write(root / name, name)
    return out.getvalue()

def open_zip(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        # A manifest may intentionally exclude directory metadata for a static HTTP byte tree.
        # Always inspect each ZipInfo, never collapse names before duplicate checking.
        members = [dict(path=i.filename, sha256=sha(z.read(i)),
                        date=i.date_time, mode=(i.external_attr >> 16), directory=i.is_dir())
                   for i in z.infolist()]
        names = [m['path'] for m in members]
        files = sorted((m['path'],m['sha256']) for m in members if not m['directory'])
        return {'archive_sha256':sha(data), 'bytes':len(data), 'content_files':files,
                'duplicates':sorted({n for n in names if names.count(n)>1}),
                'members':members, 'comment_sha256':sha(z.comment), 'comment_len':len(z.comment)}

def compare(a,b):
    return {'byte_equal': a['archive_sha256']==b['archive_sha256'],
            'content_files_equal':a['content_files']==b['content_files'],
            'member_metadata_equal':a['members']==b['members'],
            'comment_equal':a['comment_sha256']==b['comment_sha256']}

def git(cwd,*argv,dates=None,tz="UTC"):
    env={**os.environ,'GIT_CONFIG_GLOBAL':'/dev/null','GIT_CONFIG_NOSYSTEM':'1',
         'GIT_AUTHOR_NAME':'Example','GIT_AUTHOR_EMAIL':'no-one@example.invalid',
         'GIT_COMMITTER_NAME':'Example','GIT_COMMITTER_EMAIL':'no-one@example.invalid',
         'GIT_AUTHOR_DATE':dates or '@1700000000 +0000','GIT_COMMITTER_DATE':dates or '@1700000000 +0000',
         'TZ':tz,'LC_ALL':'C'}
    return subprocess.check_output(['git','-C',str(cwd),*argv], env=env)

def main():
    # Exact comparison deliberately keeps locale/timezone fixed; independent variants then alter metadata.
    os.environ['TZ']='UTC'; time.tzset()
    os.environ['SOURCE_DATE_EPOCH']=str(FIXED)
    with tempfile.TemporaryDirectory() as d:
        base=Path(d)
        a,b=base/'tree-a',base/'tree-b'
        names_a=create_tree(a,0,False); names_b=create_tree(b,3600,True)
        p1=open_zip(raw(a,names_a)); p2=open_zip(raw(b,sorted(names_b)))
        order_only=open_zip(raw(a,list(reversed(names_a))))
        canonical1=open_zip(raw(a,names_a,True)); canonical2=open_zip(raw(b,names_b,True))
        # The zipapp stdlib is an actual packaging tool, not our archive writer.
        za=io.BytesIO(); zb=io.BytesIO()
        zipapp.create_archive(a,za,compressed=True); zipapp.create_archive(b,zb,compressed=True)
        appa,appb=open_zip(za.getvalue()),open_zip(zb.getvalue())
        mode_path = b/'__main__.py'; mode_path.chmod(0o755)
        # A byte-content-only manifest cannot certify an executable-distribution contract.
        mode_a=open_zip(raw(b,sorted(names_b)))
        assert mode_a['members']!=p2['members'] and mode_a['content_files']==p2['content_files']
        duplicates=io.BytesIO()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            with zipfile.ZipFile(duplicates,'w') as z:
                z.writestr('same.txt',b'first'); z.writestr('same.txt',b'last')
            assert caught
        with zipfile.ZipFile(io.BytesIO(duplicates.getvalue())) as z:
            by_name=z.read('same.txt').decode(); all_values=[z.read(i).decode() for i in z.infolist()]
        assert by_name=='last' and all_values==['first','last']
        dup_inspection=open_zip(duplicates.getvalue())
        assert dup_inspection['duplicates']==['same.txt']

        # Synthetic git repo, pinned committed tree. Write worktree changes and prove which archive flags include them.
        g=base/'git'; create_tree(g,0,False)
        g.mkdir(exist_ok=True)
        git(g,'init','--initial-branch=main','--object-format=sha1')
        git(g,'add','.')
        git(g,'-c','commit.gpgSign=false','commit','-m','synthetic')
        c1=git(g,'rev-parse','HEAD').decode().strip(); t1=git(g,'rev-parse','HEAD^{tree}').decode().strip()
        v1=open_zip(git(g,'archive','--format=zip',c1))
        (g/'data/alpha.txt').write_bytes(b'dirty edit\n')
        (g/'untracked.txt').write_bytes(b'untracked\n')
        (g/'.gitattributes').write_text('data/alpha.txt export-ignore\n',encoding='utf-8')
        v1_dirty=open_zip(git(g,'archive','--format=zip',c1))
        v1_tz=open_zip(git(g,'archive','--format=zip',c1,tz="UTC-8"))
        assert not compare(v1,v1_tz)["byte_equal"] and compare(v1,v1_tz)["content_files_equal"]
        with_attr=open_zip(git(g,'archive','--format=zip','--worktree-attributes',c1))
        with_extra=open_zip(git(g,'archive','--format=zip','--add-file='+str(g/'untracked.txt'),c1))
        git(g,'-c','commit.gpgSign=false','commit','--allow-empty','-m','same tree later',dates='@1700003600 +0000')
        c2=git(g,'rev-parse','HEAD').decode().strip(); t2=git(g,'rev-parse','HEAD^{tree}').decode().strip()
        v2=open_zip(git(g,'archive','--format=zip',c2))
        f1=open_zip(git(g,'archive','--format=zip','--mtime=2023-11-14T22:13:20Z',c1))
        f2=open_zip(git(g,'archive','--format=zip','--mtime=2023-11-14T22:13:20Z',c2))
        assert t1==t2 and c1!=c2
        assert v1==v1_dirty and v1['content_files']==v2['content_files'] and v1['archive_sha256']!=v2['archive_sha256']
        assert compare(f1,f2)=={'byte_equal':False,'content_files_equal':True,'member_metadata_equal':True,'comment_equal':False}
        assert 'data/alpha.txt' not in dict(with_attr['content_files']) and 'untracked.txt' in dict(with_extra['content_files'])
        tests={
            'zip_file_mtime_only':compare(p1,p2), 'zip_member_order_only':compare(p1,order_only),
            'zip_normalized_explicit_contract':compare(canonical1,canonical2),
            'zipapp_epoch_env_set':compare(appa,appb), 'zip_mode_only':compare(p2,mode_a),
            'git_same_commit_dirty_worktree':compare(v1,v1_dirty),
            'git_same_commit_timezone_change':compare(v1,v1_tz),
            'git_different_commit_same_tree':compare(v1,v2),
            'git_different_commit_fixed_mtime':compare(f1,f2),
            'git_worktree_attributes':compare(v1,with_attr), 'git_add_untracked_file':compare(v1,with_extra)}
        assert tests['zip_normalized_explicit_contract']['byte_equal']
        assert not tests['zipapp_epoch_env_set']['byte_equal'] and tests['zipapp_epoch_env_set']['content_files_equal']
        output={'runtime':{'python':platform.python_version(),'zlib':zlib.ZLIB_RUNTIME_VERSION,
                           'git':git(g,'--version').decode().strip(),'timezone':'UTC','SOURCE_DATE_EPOCH':FIXED,
                           'zipfile_source_sha256':sha(Path(zipfile.__file__).read_bytes()),
                           'zipapp_source_sha256':sha(Path(zipapp.__file__).read_bytes())},
                'source':{'tree':t1,'commits':[c1,c2], 'content_files':p1['content_files']},
                'comparisons':tests,'info':{'plain':p1,'mtime':p2,'normalized':canonical1,'git_archive_v1':v1,
                    'git_archive_v2':v2,'git_timezone':v1_tz,'git_fixed_mtime1':f1,'git_fixed_mtime2':f2,
                    'zipapp_a':appa,'zipapp_b':appb,'duplicate_paths':dup_inspection['duplicates'],
                    'duplicate_lookup_by_name':by_name,'duplicate_all_values':all_values,
                    'worktree_attributes_paths':list(dict(with_attr['content_files'])),
                    'untracked_added_paths':list(dict(with_extra['content_files']))}}
        print(json.dumps(output,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
