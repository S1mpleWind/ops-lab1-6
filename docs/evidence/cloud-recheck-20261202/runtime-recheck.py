from pathlib import Path
import subprocess,json,time,urllib.request
e=Path('/tmp/lab1-cloud-evidence-path').read_text().strip();d=Path(e)
answers=[]
for v in ['1.0.1','1.0.0']:
 binary=Path('/home/sbse/backup/lab1-d-evidence')/f'enroll-conflict_{v}_linux_amd64/enroll-conflict'
 with (d/f'runtime-v{v}.log').open('w') as log:
  p=subprocess.Popen([str(binary),'-addr','127.0.0.1:18761'],stdout=log,stderr=subprocess.STDOUT)
  try:
   for _ in range(30):
    try:
     with urllib.request.urlopen('http://127.0.0.1:18761/version',timeout=2) as r:body=r.read().decode()
     break
    except OSError:time.sleep(.2)
   else:raise RuntimeError('service not ready')
   payload=json.loads(body);assert payload['version']==v,payload
   answers.append({'expected_version':v,'binary':str(binary),'url':'http://127.0.0.1:18761/version','response':payload})
  finally:p.terminate();p.wait(timeout=10)
(d/'runtime-and-rollback.json').write_text(json.dumps(answers,indent=2))
subprocess.run(['tar','-czf','/tmp/lab1-cloud-evidence.tar.gz','-C',e,'.'],check=True)
print(json.dumps(answers))
