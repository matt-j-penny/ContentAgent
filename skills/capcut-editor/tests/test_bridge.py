import importlib.util,json,os,sys,tempfile,types
from pathlib import Path
from unittest.mock import patch
class FakeModule(types.ModuleType):
 def __getattr__(self,name): return lambda *a,**k: None
sys.modules['ApplicationServices']=FakeModule('ApplicationServices')
sys.modules['Quartz']=FakeModule('Quartz')
p=Path(__file__).resolve().parents[1]/'scripts'/'capcut-bridge.py'
spec=importlib.util.spec_from_file_location('bridge',p);b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
with tempfile.TemporaryDirectory() as tmp:
 root=Path(tmp);job=root/'projects'/'demo';(job/'raw').mkdir(parents=True);(job/'transcript').mkdir();(job/'raw'/'source.mp4').write_bytes(b'synthetic source')
 plan={'fps':24,'segments':[{'clip':'source.mp4','start':0.1,'end':0.5},{'clip':'source.mp4','start':1,'end':1.5}]}; (job/'transcript'/'cuts.json').write_text(json.dumps(plan));os.environ['CONTENTAGENT_PROJECT_ROOT']=tmp
 b.probe=lambda path: (320,240,2000000,True)
 raw,cuts,w,h=b.inspect_job('demo','draft');assert (w,h)==(320,240) and len(cuts['segments'])==2
 for bad in ('../demo','.', 'a/b'):
  try:b.inspect_job(bad)
  except ValueError:pass
  else:raise AssertionError('unsafe name accepted')
 plan['segments'][1]['start']=0.3;(job/'transcript'/'cuts.json').write_text(json.dumps(plan))
 try:b.inspect_job('demo')
 except ValueError:pass
 else:raise AssertionError('overlapping cuts accepted')
 plan['segments'][1]['start']=1;(job/'transcript'/'cuts.json').write_text(json.dumps(plan));b.DRAFT_ROOT=root/'drafts';b.DRAFT_ROOT.mkdir();(b.DRAFT_ROOT/'root_meta_info.json').write_text(json.dumps({'all_draft_store':[],'draft_ids':0}))
 with patch.object(b,'app_pid',return_value=None), patch.object(b.subprocess,'run'):
  b.cmd_replay('demo','Test draft')
 data=json.loads((b.DRAFT_ROOT/'Test draft'/'draft_info.json').read_text());assert data['fps']==24 and len(data['tracks'][0]['segments'])==2 and data['duration']==900000
 assert len(json.loads((b.DRAFT_ROOT/'root_meta_info.json').read_text())['all_draft_store'])==1
 with patch.object(b,'app_pid',return_value=123):
  try:b.cmd_replay('demo','Other draft')
  except SystemExit:pass
  else:raise AssertionError('open app accepted')
 assert not (b.DRAFT_ROOT/'Other draft').exists()
 b.BACKUPS=root/'backups';d=b.DRAFT_ROOT/'Test draft';(d/'Timelines'/'a').mkdir(parents=True);(d/'Timelines'/'a'/'x.json').write_text('native');before=(d/b.DRAFT_FILE).read_text()
 with patch.object(b,'app_pid',return_value=123), patch.object(b,'CLOSE_OK',False):
  try:b.set_transform('Test draft','main',0,scale=0.5)
  except SystemExit:pass
  else:raise AssertionError('edit while CapCut open accepted')
 assert (d/b.DRAFT_FILE).read_text()==before and not b.BACKUPS.exists()
 with patch.object(b,'app_pid',return_value=None), patch.object(b,'quit_app'):
  b.set_transform('Test draft','main',0,scale=0.5)
 seg=json.loads((d/b.DRAFT_FILE).read_text())['tracks'][0]['segments'][0];assert seg['clip']['scale']=={'x':0.5,'y':0.5}
 saved=list((b.BACKUPS/'Test draft').iterdir());assert len(saved)==1 and (saved[0]/b.DRAFT_FILE).read_text()==before and (saved[0]/'Timelines/a/x.json').read_text()=='native' and not (d/'Timelines').exists()
 for t in 'ab':(d/'Timelines'/t).mkdir(parents=True)
 now=(d/b.DRAFT_FILE).read_text()
 with patch.object(b,'app_pid',return_value=None), patch.object(b,'quit_app'):
  try:b.set_transform('Test draft','main',0,scale=0.9)
  except SystemExit:pass
  else:raise AssertionError('edit that would drop a second timeline accepted')
 assert (d/b.DRAFT_FILE).read_text()==now and len(list((d/'Timelines').iterdir()))==2
 print('Validation, synthetic draft, registry update, open-app protection, draft backup and multi-timeline protection passed')
with tempfile.TemporaryDirectory() as tmp:
 root=Path(tmp);(root/'projects/demo/assets').mkdir(parents=True);(root/'projects/demo/assets/hook.mov').write_bytes(b'x')
 (root/'projects/demo/graphics-plan.json').write_text(json.dumps({'graphics':[{'id':'hook','start':0.0},{'id':'not-rendered','t':3}]}))
 os.environ['CONTENTAGENT_PROJECT_ROOT']=str(root);d={'materials':{'videos':[]},'tracks':[]}
 with patch.object(b,'edit_draft',lambda name,mutate:mutate(d,root)), patch.object(b,'local_media',lambda f,p:p), patch.object(b,'probe',lambda p:(320,240,2000000,False)), patch.object(b,'segment_extras',lambda m:[]):
  b.cmd_graphics('Test draft','demo')
 assert [s['target_timerange']['start'] for t in d['tracks'] for s in t['segments']]==[0]
 print('Graphics plan is read from the project folder and includes a graphic at 0:00')
