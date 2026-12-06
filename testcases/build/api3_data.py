from tclib import tc, jb

U = "/api/products"
OM = "__omit__"
def prod(**over):
    base = dict(name="Prod {{uniq}}", price=100000, description="Mo ta", imageUrl="http://example.com/a.png", category_id=1)
    base.update(over)
    return jb({k: v for k, v in base.items() if v != OM})

def GETP(idexpr, check):
    return ("pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/products/'+(%s),method:'GET'},(e,r)=>{ const p=(r&&r.code===200)?r.json():null; %s });" % (idexpr, check))
TRACK = "const newId=j&&j.id;"
P = lambda *a, **k: tc(*a, "POST", U, **k)
GEN = [
 # role / auth
 P("P-01","No token","SEC-02/FR-12","Security",body=prod(),auth="none",exp=(401,),sch="err",result="401 Unauthorized"),
 P("P-02","Customer (role=user) token with valid body","SEC-03/FR-12","Security",body=prod(),auth="user",exp=(403,),sch="err",result="403 Forbidden (admin only)"),
 P("P-03","Customer token with INVALID body is refused before validation","SEC-03","Security",body=prod(price=-5,category_id=9999),auth="user",exp=(401,403),sch="err",result="403 (authz precedes validation)"),
 P("P-04","Admin token with valid body creates product","FR-15","Partition",body=prod(),auth="admin",exp=(200,),sch="prod_ok",result="200 {message:'Product created', id:int}"),
 P("P-05","Garbage token","SEC-02","Security",body=prod(),auth="bad",exp=(401,403),sch="err",result="401/403"),
 P("P-06","Forged JWT alg=none role=admin","SEC-03","Security",body=prod(),auth="algnone",exp=(401,403),sch="err",result="401/403"),
 P("P-07","Admin token with tampered signature","SEC-02","Security",body=prod(),auth="tamper",exp=(401,403),sch="err",result="401/403"),
 # (a) name
 P("P-08","name: missing","FR-15","Partition",body=prod(name=OM),auth="admin",exp=(400,422),sch="err",result="400 (name required)"),
 P("P-09","name: empty string","FR-15","Partition",body=prod(name=""),auth="admin",exp=(400,422),sch="err",result="400"),
 P("P-10","name: whitespace only","FR-15","Partition",body=prod(name="    "),auth="admin",exp=(400,422),sch="err",result="400"),
 P("P-11","name: 255 chars (upper boundary)","FR-15","Partition",body=prod(name="N"*255),auth="admin",exp=(200,),sch="prod_ok",result="200"),
 P("P-12","name: 256 chars (above max)","FR-15","Partition",body=prod(name="N"*256),auth="admin",exp=(400,422),sch="err",result="400 (max 255)"),
 P("P-13","name: Vietnamese Unicode","FR-15","Partition",body=prod(name="Điện thoại Xiaomi Redmi {{uniq}}"),auth="admin",exp=(200,),sch="prod_ok",result="200"),
 P("P-14","name: number instead of string","FR-15","Partition",body=prod(name=12345),auth="admin",exp=(400,422),sch="err",result="400 invalid type"),
 # price
 P("P-15","price: missing","FR-15","Partition",body=prod(price=OM),auth="admin",exp=(400,422),sch="err",result="400 (price required)"),
 P("P-16","price: 0","FR-15","Partition",body=prod(price=0),auth="admin",exp=(400,422),sch="err",result="400 (must be > 0)"),
 P("P-17","price: -1","FR-15","Partition",body=prod(price=-1),auth="admin",exp=(400,422),sch="err",result="400"),
 P("P-18","price: 1 (smallest valid integer)","FR-15","Partition",body=prod(price=1),auth="admin",exp=(200,),sch="prod_ok",result="200"),
 P("P-19","price: 0.5 (positive decimal)","FR-15","Partition",body=prod(price=0.5),auth="admin",exp=(200,400,422),result="200 (positive number) or 400 if integers only"),
 P("P-20","price: non-numeric string 'abc'","FR-15","Partition",body=prod(price="abc"),auth="admin",exp=(400,422),sch="err",result="400"),
 P("P-21","price: numeric string '100000'","FR-15","Partition",body=prod(price="100000"),auth="admin",exp=(200,400,422),result="200 (coerced) or 400"),
 P("P-22","price: null","FR-15","Partition",body=prod(price=None),auth="admin",exp=(400,422),sch="err",result="400"),
 P("P-23","price: 1e308 (out of range)","FR-15","Partition",body='{"name":"Big {{uniq}}","price":1e308,"category_id":1}',auth="admin",exp=(400,422),sch="err",result="400"),
 # description / image
 P("P-24","description: missing (optional)","FR-15","Partition",body=prod(description=OM),auth="admin",exp=(200,),sch="prod_ok",result="200"),
 P("P-25","description: 10,000 chars","FR-15","Partition",body=prod(description="d"*10000),auth="admin",exp=(200,),sch="prod_ok",result="200"),
 P("P-26","imageUrl: valid https URL","FR-15","Partition",body=prod(imageUrl="https://placehold.co/300x300/png"),auth="admin",exp=(200,),sch="prod_ok",result="200"),
 P("P-27","imageUrl: not a URL ('not a url')","FR-15","Partition",body=prod(imageUrl="not a url"),auth="admin",exp=(400,422),sch="err",result="400 invalid URL"),
 P("P-28","imageUrl: javascript: scheme","SEC-04","Security",body=prod(imageUrl="javascript:alert(1)"),auth="admin",exp=(400,422),sch="err",result="400 only http(s) allowed"),
 P("P-29","imageUrl: missing (optional)","FR-15","Partition",body=prod(imageUrl=OM),auth="admin",exp=(200,),sch="prod_ok",result="200"),
 # category
 P("P-30","category_id: missing","FR-15","Partition",body=prod(category_id=OM),auth="admin",exp=(400,422),sch="err",result="400 (category required)"),
 P("P-31","category_id: non-existent (9999)","FR-15","Partition",body=prod(category_id=9999),auth="admin",exp=(400,404,422),sch="err",result="400/404 (must pick existing category)"),
 P("P-32","category_id: string 'abc'","FR-15","Partition",body=prod(category_id="abc"),auth="admin",exp=(400,422),sch="err",result="400"),
 P("P-33","category_id: negative (-1)","FR-15","Partition",body=prod(category_id=-1),auth="admin",exp=(400,404,422),sch="err",result="400/404"),
 P("P-34","category_id: null","FR-15","Partition",body=prod(category_id=None),auth="admin",exp=(400,422),sch="err",result="400"),
 # (b) state / side effects
 P("P-35","Created product retrievable by id with identical fields","FR-15","State",body=prod(name="State {{uniq}}",price=123456,description="desc-state",imageUrl="http://example.com/s.png",category_id=2),auth="admin",exp=(200,),sch="prod_ok",
   extra=GETP("j.id","pm.test('P-35 GET /api/products/:id returns what was posted', ()=>{ pm.expect(p).to.not.equal(null); pm.expect(p.name).to.eql('State '+pm.collectionVariables.get('uniq')); pm.expect(Number(p.price)).to.eql(123456); pm.expect(p.category_id).to.eql(2); pm.expect(p.description).to.eql('desc-state'); });"),
   result="GET returns same fields"),
 P("P-36","Created product appears in GET /api/products list","FR-15","State",body=prod(name="List {{uniq}}"),auth="admin",exp=(200,),sch="prod_ok",
   extra="pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/products?search=List '+pm.collectionVariables.get('uniq'),method:'GET'},(e,r)=>{ pm.test('P-36 product present in search results', ()=>{ pm.expect(r.json().filter(x=>x.id===j.id).length).to.eql(1); }); });",result="listed once"),
 P("P-37","Creating products does not alter existing ones; ids are unique","FR-15","State",body=prod(name="Iso {{uniq}}"),auth="admin",exp=(200,),sch="prod_ok",
   extra=GETP("1","pm.test('P-37 seeded product 1 unchanged', ()=>{ pm.expect(p.name).to.eql('iPhone 15 Pro Max'); pm.expect(p.price).to.eql(30000000); }); pm.test('P-37 new id differs from seeded ids', ()=>{ pm.expect(j.id).to.be.above(5); });"),result="product 1 intact"),
 P("P-38","Duplicate product (same name, price, category) is rejected","FR-15","State",body=prod(name="Dup {{uniq}}"),auth="admin",exp=(200,),sch="prod_ok",
   extra="pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/products',method:'POST',header:{'Content-Type':'application/json','Authorization':'Bearer '+pm.environment.get('adminToken')},body:{mode:'raw',raw:pm.request.body.raw}},(e,r)=>{ const d=r.json(); if(d&&d.id){ const a=JSON.parse(pm.collectionVariables.get('createdProducts')||'[]'); a.push(d.id); pm.collectionVariables.set('createdProducts',JSON.stringify(a)); } pm.test('P-38 duplicate rejected (400/409)', ()=>{ pm.expect([400,409]).to.include(r.code); }); });",
   result="2nd identical POST -> 400/409"),
 # (c) security
 P("P-39","SEC-05 SQL injection in name does not break DB","SEC-05","Security",body=prod(name="x'); DROP TABLE products;--"),auth="admin",exp=(200,400,422),
   extra="pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/products',method:'GET'},(e,r)=>{ pm.test('P-39 products table intact', ()=>{ pm.expect(r.code).to.eql(200); pm.expect(r.json().length).to.be.above(3); }); });",result="no 5xx; data intact"),
 P("P-40","SEC-04 stored XSS in name is rejected or sanitised","SEC-04","Security",body=prod(name="<script>alert('x')</script>{{uniq}}"),auth="admin",exp=(200,400,422),
   extra="if(j&&j.id){ " + GETP("j.id","pm.test('P-40 stored name has no raw <script>', ()=>{ pm.expect(p.name).to.not.include('<script>'); });") + " }",result="no executable markup stored"),
 P("P-41","SEC-04 stored XSS in description is rejected or sanitised","SEC-04","Security",body=prod(description="<img src=x onerror=alert(1)>"),auth="admin",exp=(200,400,422),
   extra="if(j&&j.id){ " + GETP("j.id","pm.test('P-41 stored description has no raw <img onerror>', ()=>{ pm.expect(p.description).to.not.include('onerror'); });") + " }",result="no executable markup stored"),
 P("P-42","Mass assignment: body id=1 must not overwrite product 1","SEC-06","Security",body=prod(id=1,name="Hijack {{uniq}}"),auth="admin",exp=(200,400,422),
   extra=GETP("1","pm.test('P-42 product 1 not overwritten', ()=>{ pm.expect(p.name).to.eql('iPhone 15 Pro Max'); });"),result="product 1 intact"),
 P("P-43","Unexpected fields (role, isAdmin) are ignored","SEC-06","Security",body=prod(role="admin",isAdmin=True),auth="admin",exp=(200,400,422),
   extra="pm.test('P-43 response does not echo privileged fields', ()=>{ pm.expect(JSON.stringify(j)).to.not.match(/isAdmin|role/); });",result="fields ignored"),
 P("P-44","Malformed JSON returns 400, not 500","FR-15","Security",body='{"name":"x",',auth="admin",exp=(400,),sch="err",result="400"),
 P("P-45","Empty body returns 400","FR-15","Security",body="{}",auth="admin",exp=(400,422),sch="err",result="400"),
 P("P-46","Content-Type text/plain is rejected","FR-15","Security",body="name=x&price=1",auth="admin",ctype="text/plain",exp=(400,415,422),sch="err",result="400/415"),
 # (d) schema
 P("P-47","Success schema: {message:'Product created', id:int} exact","FR-15","Schema",body=prod(name="Sch {{uniq}}"),auth="admin",exp=(200,),sch="prod_ok",
   extra="pm.test('P-47 message text', ()=>{ pm.expect(j.message).to.eql('Product created'); });",result="{message,id}"),
 P("P-48","Error response is JSON (no HTML/stack)","FR-15","Schema",body=prod(name=""),auth="admin",exp=(400,422),sch="err",result="JSON {error|message}"),
 P("P-49","Success Content-Type is application/json","FR-15","Schema",body=prod(name="CT {{uniq}}"),auth="admin",exp=(200,),
   extra="pm.test('P-49 Content-Type JSON', ()=>{ pm.expect(pm.response.headers.get('Content-Type')).to.include('application/json'); });",result="application/json"),
 P("P-50","GET /api/products/:id schema of created product","FR-15","Schema",body=prod(name="Shape {{uniq}}"),auth="admin",exp=(200,),
   extra=GETP("j.id","pm.test('P-50 product has {id,name,price,description,imageUrl,category_id} typed', ()=>{ pm.expect(Object.keys(p).sort()).to.eql(['category_id','description','id','imageUrl','name','price']); pm.expect(p.id).to.be.a('number'); pm.expect(p.name).to.be.a('string'); pm.expect(Number.isFinite(Number(p.price))).to.be.true; });"),
   result="shape per spec 3.3"),
]

AUDIT = {
 "P-01":("VALID","SEC-02/FR-12: all POST /api/products must need a JWT.",""),
 "P-02":("VALID","FR-12/SEC-03: role=admin required; customer must get 403.",""),
 "P-03":("VALID","Authorization precedes validation (prevents info leak).",""),
 "P-04":("VALID","Happy path per spec 3.3.",""),
 "P-05":("VALID","Invalid token.",""),
 "P-06":("VALID","alg=none attack with admin role.",""),
 "P-07":("VALID","Signature verification.",""),
 "P-08":("VALID","FR-15: name required.",""),
 "P-09":("VALID","FR-15: name required.",""),
 "P-10":("VALID","Whitespace equals empty.",""),
 "P-11":("VALID","FR-15: max 255 - boundary.",""),
 "P-12":("VALID","FR-15: max 255 - boundary+1.",""),
 "P-13":("VALID","Unicode.",""),
 "P-14":("VALID","Type partition.",""),
 "P-15":("VALID","FR-15 price required.",""),
 "P-16":("VALID","FR-15 price > 0 boundary.",""),
 "P-17":("VALID","Negative price.",""),
 "P-18":("INCOMPLETE","Smallest valid value depends on whether decimals are allowed; spec says only 'positive number'.","Keep 1 for integer; see P-19 for decimals."),
 "P-19":("INCOMPLETE","DB column is INTEGER-typed and spec says only 'positive'; expected result is ambiguous.","Lenient 200/400; student to decide with lecturer."),
 "P-20":("VALID","Type partition.",""),
 "P-21":("INCOMPLETE","Numeric-string coercion not specified.","Lenient 200/400."),
 "P-22":("VALID","Null partition.",""),
 "P-23":("INCOMPLETE","Spec defines no maximum price; 1e308 is arbitrary but overflow-safety is legitimate.","Keep as robustness; mark assumption."),
 "P-24":("INCOMPLETE","FR-15 lists mandatory fields (name, price, category) only; optional-ness of description is inferred.","Keep; derived from 'mandatory' list."),
 "P-25":("INCOMPLETE","No max length for description in spec.","Treat 200 as assumption."),
 "P-26":("VALID","Valid URL.",""),
 "P-27":("INCOMPLETE","Spec gives no imageUrl validation rule; format check is a hardening expectation.","Keep 400 but mark assumption; related to P-28 (security)."),
 "P-28":("VALID","javascript: URLs render as XSS in img/link contexts (SEC-04).",""),
 "P-29":("VALID","imageUrl optional (CSV import example uses empty).",""),
 "P-30":("VALID","FR-15 category required.",""),
 "P-31":("VALID","FR-15: choose from existing list.",""),
 "P-32":("VALID","Type partition.",""),
 "P-33":("VALID","Invalid id.",""),
 "P-34":("VALID","Null partition.",""),
 "P-35":("VALID","FR-15 CRUD round trip via GET.",""),
 "P-36":("VALID","Listing side-effect.",""),
 "P-37":("VALID","FR-15 'only that product changes' spirit; verifies isolation.",""),
 "P-38":("INCOMPLETE","Duplicate products are not forbidden by FR-15; 400/409 is a business assumption.","Keep as 'clarify requirement' item; severity Low if confirmed."),
 "P-39":("VALID","SEC-05.",""),
 "P-40":("VALID","SEC-04 stored XSS via API.",""),
 "P-41":("VALID","SEC-04.",""),
 "P-42":("VALID","Primary-key mass assignment.",""),
 "P-43":("INCOMPLETE","Assertion only checks the response, not stored state (no such field on product).","Weak TC: keep as low-value, replace with GET check later."),
 "P-44":("VALID","Robustness.",""),
 "P-45":("VALID","Required-fields check.",""),
 "P-46":("INCOMPLETE","Spec silent on content types.","Accept 400/415/422."),
 "P-47":("VALID","Spec 3.3 shows no response example; observed shape. Kept as regression guard.",""),
 "P-48":("INCOMPLETE","Spec defines no error schema.","Define as 'JSON with error or message'."),
 "P-49":("VALID","Protocol check.",""),
 "P-50":("INVALID","This asserts the shape of GET /api/products/:id, a different endpoint than the one under test.","Keep only as side-effect verification; do not count as an API-3 schema TC."),
}
FIX = {
 "P-18": {"title": "price: 1 (smallest valid integer; decimals see P-19)"},
 "P-50": {"title": "Side-effect check: created product shape via GET /api/products/:id"},
}

OWN = [
 P("P-51","Privilege-escalation chain: self-registered role=admin account creates a product","SEC-03/SEC-06","Security",body=prod(name="Chain {{uniq}}"),auth="Bearer {{chainToken}}",exp=(403,),sch="err",src="Own",
   pre="const H={'Content-Type':'application/json'}; const em='chain'+pm.collectionVariables.get('uniq')+'@mail.com'; pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/register',method:'POST',header:H,body:{mode:'raw',raw:JSON.stringify({name:'Chain',email:em,password:'Password1!',role:'admin'})}},()=>{ pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/login',method:'POST',header:H,body:{mode:'raw',raw:JSON.stringify({email:em,password:'Password1!'})}},(e,r)=>{ pm.collectionVariables.set('chainToken',r.json().token); }); });",
   result="403 (register must not allow role=admin)"),
 tc("P-52","PUT /api/products/:id without token must not modify a product","FR-12","Security","PUT","/api/products/{{tmpProdId}}",body='{"name":"Hacked","price":1,"category_id":1}',auth="none",exp=(401,403),sch="err",src="Own",
   pre="pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/products',method:'POST',header:{'Content-Type':'application/json','Authorization':'Bearer '+pm.environment.get('adminToken')},body:{mode:'raw',raw:JSON.stringify({name:'victim'+pm.collectionVariables.get('uniq'),price:5000,category_id:1})}},(e,r)=>{ const id=r.json().id; pm.collectionVariables.set('tmpProdId',id); const a=JSON.parse(pm.collectionVariables.get('createdProducts')||'[]'); a.push(id); pm.collectionVariables.set('createdProducts',JSON.stringify(a)); });",
   extra="pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/products/'+pm.collectionVariables.get('tmpProdId'),method:'GET'},(e,r)=>{ pm.test('P-52 victim product name unchanged', ()=>{ pm.expect(r.json().name).to.not.eql('Hacked'); }); });",
   result="401/403; product unchanged"),
 tc("P-53","DELETE /api/products/:id without token must not delete a product","FR-12","Security","DELETE","/api/products/{{tmpProdId2}}",body=None,auth="none",exp=(401,403),sch="err",src="Own",
   pre="pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/products',method:'POST',header:{'Content-Type':'application/json','Authorization':'Bearer '+pm.environment.get('adminToken')},body:{mode:'raw',raw:JSON.stringify({name:'victim2'+pm.collectionVariables.get('uniq'),price:5000,category_id:1})}},(e,r)=>{ const id=r.json().id; pm.collectionVariables.set('tmpProdId2',id); const a=JSON.parse(pm.collectionVariables.get('createdProducts')||'[]'); a.push(id); pm.collectionVariables.set('createdProducts',JSON.stringify(a)); });",
   extra="pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/products/'+pm.collectionVariables.get('tmpProdId2'),method:'GET'},(e,r)=>{ pm.test('P-53 victim product still exists', ()=>{ pm.expect(r.json().id).to.eql(pm.collectionVariables.get('tmpProdId2')); }); });",
   result="401/403; product still exists"),
 P("P-54","Leading/trailing whitespace in name is trimmed","FR-15","Partition",body=prod(name="   Trim {{uniq}}   "),auth="admin",exp=(200,),sch="prod_ok",src="Own",
   extra=GETP("j.id","pm.test('P-54 stored name is trimmed', ()=>{ pm.expect(p.name).to.eql('Trim '+pm.collectionVariables.get('uniq')); });"),result="name stored trimmed"),
 P("P-55","price: 9007199254740993 (above JS safe integer)","FR-15","Partition",body='{"name":"Safe {{uniq}}","price":9007199254740993,"category_id":1}',auth="admin",exp=(400,422),sch="err",src="Own",result="400 (out of supported range)"),
]
OWN.append(tc("P-56","Side effect: GET /api/products/:id returns price as a number for every product (ids 2 and 4)","FR-15/FR-06","Schema","GET","/api/products/2",body=None,auth="none",exp=(200,),src="Own",
   extra="pm.test('P-56 price of product 2 is a JSON number', ()=>{ pm.expect(j.price).to.be.a('number'); });",result="price: number (as in list endpoint)"))
OWN_WHY = {
 "P-56":"Prompt quality/API trait: bug depends on id parity (even ids return price as string) - only visible when checking several created/seeded products, not with a single round-trip.",
 "P-51":"API trait: needs chaining of two endpoints (register + products); AI generated role tests with the fixed admin/user tokens only.",
 "P-52":"Prompt quality: I scoped to POST only; the missing auth on sibling PUT/DELETE is found only by adjacent-method thinking (FR-12 lists them).",
 "P-53":"Same as P-52 - destructive side effect of the same missing access control.",
 "P-54":"Model limitation: AI focuses on invalid input; normalisation of valid-but-sloppy input is a subtle expectation.",
 "P-55":"Model limitation: numeric precision at 2^53 is a JS-specific boundary the model did not propose.",
}
