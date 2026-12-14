import json, sqlite3, os
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parent
DB=Path(os.environ.get('AGRIMARKET_DB',ROOT/'agrimarket.db'))
CATS=['Verduras','Frutas','Tubérculos','Granos']
def connect():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); return c
def init():
    with connect() as c:
        c.executescript('CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY,name TEXT NOT NULL,category TEXT NOT NULL,producer TEXT NOT NULL,price INTEGER CHECK(price>0),stock INTEGER CHECK(stock>=0)); CREATE TABLE IF NOT EXISTS requests(id INTEGER PRIMARY KEY,product_id INTEGER REFERENCES products(id),quantity INTEGER CHECK(quantity>0),total INTEGER,status TEXT DEFAULT "Pendiente",created TEXT DEFAULT CURRENT_TIMESTAMP);')
        if not c.execute('SELECT 1 FROM products LIMIT 1').fetchone():
            c.executemany('INSERT INTO products(name,category,producer,price,stock) VALUES(?,?,?,?,?)',[('Tomate chonto fresco','Verduras','Finca El Porvenir',4500,25),('Fresa de cultivo local','Frutas','Huerta La Esperanza',8500,18),('Papa pastusa','Tubérculos','Cultivos del Sur',3200,40),('Zanahoria fresca','Verduras','Finca El Porvenir',3500,20),('Maíz amarillo','Granos','Semillas Andinas',4200,30),('Manzana nacional','Frutas','Huerta La Esperanza',7000,15)])
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw): super().__init__(*a,directory=str(ROOT/'public'),**kw)
    def send_json(self,data,status=200):
        b=json.dumps(data,ensure_ascii=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        p=urlsplit(self.path).path
        if p not in ['/api/products','/api/requests']:
            if p.startswith('/api/'): return self.send_json({'error':'Ruta inexistente'},404)
            return super().do_GET()
        with connect() as c:
            q='SELECT * FROM products ORDER BY id DESC' if p.endswith('products') else 'SELECT r.*,p.name,p.producer FROM requests r JOIN products p ON p.id=r.product_id ORDER BY r.id DESC'
            self.send_json([dict(r) for r in c.execute(q)])
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=8192: raise ValueError('Tamaño de solicitud inválido')
            d=json.loads(self.rfile.read(n)); assert isinstance(d,dict)
            def txt(k):
                v=d[k]; assert isinstance(v,str) and 1<=len(v.strip())<=100; return v.strip()
            def num(k,lo=1,hi=10000000):
                v=d[k]; assert type(v)==int and lo<=v<=hi; return v
            with connect() as c:
                if self.path=='/api/products':
                    cat=txt('category'); assert cat in CATS
                    cur=c.execute('INSERT INTO products(name,category,producer,price,stock) VALUES(?,?,?,?,?)',(txt('name'),cat,txt('producer'),num('price'),num('stock',1,100000)))
                elif self.path=='/api/requests':
                    pid=num('product_id'); qty=num('quantity',1,100000); c.execute('BEGIN IMMEDIATE'); p=c.execute('SELECT * FROM products WHERE id=?',(pid,)).fetchone()
                    if not p: return self.send_json({'error':'Producto inexistente'},404)
                    if qty>p['stock']: return self.send_json({'error':'Cantidad superior a la disponibilidad'},400)
                    cur=c.execute('INSERT INTO requests(product_id,quantity,total) VALUES(?,?,?)',(pid,qty,qty*p['price']))
                    # Una solicitud no reserva inventario ni confirma una venta.
                else: return self.send_json({'error':'Ruta inexistente'},404)
                ident=cur.lastrowid
            self.send_json({'id':ident},201)
        except (ValueError,KeyError,TypeError,AssertionError): self.send_json({'error':'Revisa los campos y valores ingresados'},400)
if __name__=='__main__':
    init(); print('AgriMarket: http://127.0.0.1:8000',flush=True); ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
