"""Package only web-facing files from a fresh, tested build for an empty WHC docroot."""
import argparse
import hashlib
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

ROOT=Path(__file__).resolve().parent
def inventory(root):
    entries={}
    for obj in root.rglob('*'):
        if obj.is_symlink(): raise ValueError(obj)
        if not obj.is_file():continue
        key=obj.relative_to(root).as_posix()
        if key not in ('.htaccess','fr/.htaccess'):
            if any(part.startswith('.') for part in key.split('/')) or obj.suffix not in (
                '.html','.webp','.png','.ico','.svg','.css','.js','.woff2','.xml','.txt','.webmanifest'):
                raise ValueError('Unexpected upload file '+key)
        entries[key]=hashlib.sha256(obj.read_bytes()).hexdigest()
    return entries

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output_zip',type=Path)
    p.add_argument('--src',type=Path,default=ROOT/'dist')
    args=p.parse_args()
    src=args.src.resolve()
    target=args.output_zip.resolve()
    if target.exists() or src in target.parents:raise FileExistsError(target)
    inventory1=inventory(src)
    required={'index.html','fr.html','404.html','fr/404.html','.htaccess','fr/.htaccess','assets/site.js',
              'assets/style.css','sitemap.xml','robots.txt','llms.txt'}
    if not required<=inventory1.keys() or sum(name.endswith('.html') for name in inventory1)!=2722:
        raise ValueError('Incomplete build')
    target.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as folder:
        tmp=Path(folder)/'package.zip'
        with ZipFile(tmp,'x',ZIP_DEFLATED,compresslevel=8) as archive:
            for name in sorted(inventory1):
                archive.write(src/name,name)
        restored=Path(folder)/'unpacked'
        with ZipFile(tmp) as check:
            check.extractall(restored)
        if inventory(restored)!=inventory1:raise ValueError('ZIP content mismatch')
        shutil.copyfile(tmp,target)
    print('Verified',len(inventory1),'web files including both .htaccess files')
    print('Bytes',target.stat().st_size)
    print('SHA256',hashlib.sha256(target.read_bytes()).hexdigest())
if __name__=='__main__':main()
