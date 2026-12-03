from pathlib import Path
import subprocess,os,json,hashlib,time,socket,shutil,datetime
base=Path('/home/sbse/lab1-cloud-recheck-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
base.mkdir(); evidence=base/'evidence';evidence.mkdir()
env=os.environ.copy();env['PATH']='/home/sbse/go/pkg/mod/golang.org/toolchain@v0.0.1-go1.26.0.linux-amd64/bin:'+env['PATH'];env['GOTOOLCHAIN']='local'
def run(args,cwd,log):
 p=subprocess.run(args,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 with (evidence/log).open('a') as f:f.write('$ '+' '.join(args)+'\n'+p.stdout+'\nexit='+str(p.returncode)+'\n')
 if p.returncode:raise RuntimeError(p.stdout)
 return p.stdout
run(['bash','-c','date -Iseconds; hostname; uname -a; cat /etc/os-release; go version; git --version; make --version | head -1; tar --version | head -1; gzip --version | head -1'],base,'host.txt')
project=base/'project';template=base/'template'
run(['git','clone','/tmp/lab1-recheck-source.bundle',str(project)],base,'setup.txt')
run(['git','remote','set-url','origin','https://github.com/S1mpleWind/ops-lab1-6.git'],project,'setup.txt')
run(['git','clone','https://github.com/zilinglius/operations-2026-lab1-sample.git',str(template)],base,'setup.txt')
run(['git','checkout','--detach','7b63b41c13f061439997b0e6e4eaa2af922a7aa1'],template,'setup.txt')
def build(repo,label,num,extra):
 args=['make','package','VERSION=1.0.0','BUILD_NO='+str(num)]+extra
 run(args,repo,label+'.log')
 d=repo/'dist/enroll-conflict_1.0.0_linux_amd64';binary=d/'enroll-conflict';tarball=Path(str(d)+'.tar.gz')
 result={'binary_sha256':hashlib.sha256(binary.read_bytes()).hexdigest(),'archive_sha256':hashlib.sha256(tarball.read_bytes()).hexdigest(),'BUILD_INFO':(d/'BUILD_INFO').read_text(),'go_version_m':run(['go','version','-m',str(binary)],repo,label+'.log'),'git_status':run(['git','status','--porcelain'],repo,label+'.log')}
 (evidence/(label+'-BUILD_INFO')).write_text(result['BUILD_INFO'])
 (evidence/(label+'.json')).write_text(json.dumps(result,indent=2))
 return result
results={'host':socket.gethostname(),'started_at':datetime.datetime.now().astimezone().isoformat()}
results['task0_clean']=build(template,'task0-clean',1,[])
with (template/'conflict.go').open('a') as f:f.write('\n// Cloud baseline experiment: uncommitted comment.\n')
results['task0_dirty']=build(template,'task0-dirty',1,[])
run(['git','restore','conflict.go'],template,'task0-restore.txt')
results['task0_restored_status']=run(['git','status','--porcelain'],template,'task0-restore.txt')
sha='989ebe3e77af41d810261a71ec4df0877ffc28e7'
run(['git','checkout','--detach',sha],project,'setup.txt')
extra=['RUN_ID=12345','COMMIT='+sha]
results['build1']=build(project,'build1',7,extra)
time.sleep(3)
results['build2']=build(project,'build2',7,extra)
results['build3']=build(project,'build3',8,extra)
mf=project/'Makefile';original=mf.read_text();assert '--mtime=@0' in original
mf.write_text(original.replace('--mtime=@0',''))
results['build4']=build(project,'build4',7,extra)
time.sleep(3)
results['build5']=build(project,'build5',7,extra)
run(['git','restore','Makefile'],project,'build-restore.txt')
results['build_restored_status']=run(['git','status','--porcelain'],project,'build-restore.txt')
for version in ['1.0.0','1.0.1']:
 asset=Path('/home/sbse/backup/lab1-d-evidence')/f'enroll-conflict_{version}_linux_amd64.tar.gz'
 run(['bash','scripts/trace.sh',str(asset),str(project)],project,'trace-v'+version+'.txt')
results['checks']={'baseline_info_same':results['task0_clean']['BUILD_INFO']==results['task0_dirty']['BUILD_INFO'],'baseline_binary_changed':results['task0_clean']['binary_sha256']!=results['task0_dirty']['binary_sha256'],'fixed_binary_same':results['build1']['binary_sha256']==results['build2']['binary_sha256'],'fixed_archive_same':results['build1']['archive_sha256']==results['build2']['archive_sha256'],'buildno_changes_binary':results['build1']['binary_sha256']!=results['build3']['binary_sha256'],'buildno_changes_archive':results['build1']['archive_sha256']!=results['build3']['archive_sha256'],'mtime_binary_same':results['build4']['binary_sha256']==results['build5']['binary_sha256'],'mtime_archive_changes':results['build4']['archive_sha256']!=results['build5']['archive_sha256'],'restored_clean':not results['task0_restored_status'] and not results['build_restored_status']}
assert all(results['checks'].values()),results['checks']
(evidence/'results.json').write_text(json.dumps(results,indent=2))
shutil.copyfile(__file__,evidence/'recheck.py')
Path('/tmp/lab1-cloud-evidence-path').write_text(str(evidence))
run(['tar','-czf','/tmp/lab1-cloud-evidence.tar.gz','-C',str(evidence),'.'],base,'archive.txt')
print(base);print(json.dumps(results['checks']))
