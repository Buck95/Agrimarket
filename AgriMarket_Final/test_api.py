import unittest,tempfile,subprocess,sys,os,time,json,urllib.request,urllib.error
from pathlib import Path
class API(unittest.TestCase):
 def test_workflow(self):
  with tempfile.TemporaryDirectory() as d:
   env=dict(os.environ,AGRIMARKET_DB=str(Path(d)/'test.db'))
   def start():
    p=subprocess.Popen([sys.executable,'server.py'],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(2);self.assertIsNone(p.poll());return p
   def call(path,data=None):
    try:
     with urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8000/api/'+path,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json'})) as r:return r.status,json.load(r)
    except urllib.error.HTTPError as e:return e.code,json.load(e)
   p=start()
   try:
    self.assertEqual(call('products')[0],200)
    product=dict(name='Aguacate',category='Frutas',producer='Finca Demo',price=6000,stock=10)
    status,row=call('products',product);self.assertEqual(status,201);pid=row['id']
    self.assertEqual(call('requests',dict(product_id=pid,quantity=2))[0],201)
    self.assertEqual(call('requests',dict(product_id=pid,quantity=11))[0],400)
    self.assertEqual(call('products',dict(product,price=-1))[0],400)
    self.assertTrue(any(r['product_id']==pid and r['total']==12000 for r in call('requests')[1]))
   finally:p.terminate();p.wait()
   p=start()
   try:self.assertTrue(any(r['product_id']==pid for r in call('requests')[1]));self.assertTrue(any(r['id']==pid for r in call('products')[1]))
   finally:p.terminate();p.wait()
if __name__=='__main__':unittest.main(verbosity=2)
