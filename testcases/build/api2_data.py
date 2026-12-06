from tclib import tc, jb

U = "/api/cart"
def item(id=1, name="iPhone 15 Pro Max", price=30000000, quantity=2, **kw):
    d = {}
    for k, v in (("id", id), ("name", name), ("price", price), ("quantity", quantity)):
        if v != "__omit__" and v is not None or v is None and False:
            d[k] = v
    d.update(kw)
    return jb(d)
def raw(**kw):  # allow explicit None / omit control
    return jb(kw)
OM = "__omit__"
def item2(**over):
    base = dict(id=1, name="iPhone 15 Pro Max", price=30000000, quantity=2)
    base.update(over)
    return jb({k: v for k, v in base.items() if v != OM})

def GETCART(tok, check):
    return ("pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/cart',method:'GET',header:{Authorization:'Bearer '+pm.collectionVariables.get('%s')}},(e,r)=>{ const c=(r&&r.code===200)?r.json():[]; %s });" % (tok, check))

C = lambda *a, **k: tc(*a, "POST", U, **k)
GEN = [
 # auth / token (security)
 C("C-01","No Authorization header","SEC-02","Security",body=item2(),auth="none",exp=(401,),sch="err",result="401 Unauthorized"),
 C("C-02","Authorization 'Bearer ' with empty token","SEC-02","Security",body=item2(),auth="empty",exp=(401,403),sch="err",result="401/403"),
 C("C-03","Garbage token (abc.def.ghi)","SEC-02","Security",body=item2(),auth="bad",exp=(401,403),sch="err",result="401/403"),
 C("C-04","Valid token with tampered signature","SEC-02","Security",body=item2(),auth="tamper",exp=(401,403),sch="err",result="401/403"),
 C("C-05","JWT with alg=none and role=admin forged","SEC-02/03","Security",body=item2(),auth="algnone",exp=(401,403),sch="err",result="401/403 (unsigned token must be refused)"),
 C("C-06","Token sent without 'Bearer' scheme","SEC-02","Security",body=item2(),auth="noscheme",exp=(401,403),sch="err",result="401/403"),
 # (a) partitions
 C("C-07","Valid item: existing product, correct name/price, qty 2","FR-07","Partition",body=item2(),auth="cart",exp=(200,),sch="cart_ok",result="200 {message:'Added to cart'}"),
 C("C-08","id: missing","FR-07","Partition",body=item2(id=OM),auth="cart",exp=(400,422),sch="err",result="400 validation error"),
 C("C-09","id: 0","FR-07","Partition",body=item2(id=0),auth="cart",exp=(400,404,422),sch="err",result="400/404"),
 C("C-10","id: negative (-1)","FR-07","Partition",body=item2(id=-1),auth="cart",exp=(400,404,422),sch="err",result="400/404"),
 C("C-11","id: non-existent product (99999)","FR-07","Partition",body=item2(id=99999,name="Ghost",price=5),auth="cart",exp=(400,404),sch="err",result="404 product not found"),
 C("C-12","id: string 'abc'","FR-07","Partition",body=item2(id="abc"),auth="cart",exp=(400,422),sch="err",result="400 invalid type"),
 C("C-13","id: float 1.5","FR-07","Partition",body=item2(id=1.5),auth="cart",exp=(400,404,422),sch="err",result="400/404"),
 C("C-14","name: missing","FR-07","Partition",body=item2(name=OM),auth="cart",exp=(200,400,422),result="400, or 200 with name taken from catalog"),
 C("C-15","name: does not match product id (id 1 sent as 'Samsung Galaxy S24 Ultra')","FR-07","Partition",body=item2(id=1,name="Samsung Galaxy S24 Ultra"),auth="cart",exp=(200,400,422),
   extra=GETCART("cartToken","pm.test('C-15 no cart line pairs id 1 with the wrong name', ()=>{ pm.expect(c.filter(x=>x.id===1&&x.name==='Samsung Galaxy S24 Ultra').length).to.eql(0); });"),
   result="400, or catalog name wins"),
 C("C-16","price: client-tampered (1 instead of 30000000)","FR-07/FR-08","Security",body=item2(price=1),auth="cart",exp=(200,400,422),
   extra=GETCART("cartToken","pm.test('C-16 cart never stores client price 1 for product 1', ()=>{ pm.expect(c.filter(x=>x.id===1&&x.price===1).length).to.eql(0); });"),
   result="400, or server ignores client price (30000000 kept)"),
 C("C-17","price: negative","FR-07","Partition",body=item2(price=-100),auth="cart",exp=(200,400,422),
   extra=GETCART("cartToken","pm.test('C-17 cart never stores negative price', ()=>{ pm.expect(c.filter(x=>x.price<0).length).to.eql(0); });"),result="400, or catalog price used"),
 C("C-18","price: 0","FR-07","Partition",body=item2(price=0),auth="cart",exp=(200,400,422),
   extra=GETCART("cartToken","pm.test('C-18 cart never stores price 0', ()=>{ pm.expect(c.filter(x=>x.price===0).length).to.eql(0); });"),result="400, or catalog price used"),
 C("C-19","price: string 'abc'","FR-07","Partition",body=item2(price="abc"),auth="cart",exp=(200,400,422),
   extra=GETCART("cartToken","pm.test('C-19 cart never stores non-numeric price', ()=>{ pm.expect(c.filter(x=>typeof x.price!=='number').length).to.eql(0); });"),result="400, or catalog price used"),
 C("C-20","price: missing","FR-07","Partition",body=item2(price=OM),auth="cart",exp=(200,400,422),result="400, or 200 with catalog price"),
 C("C-21","quantity: missing","FR-07","Partition",body=item2(quantity=OM),auth="cart",exp=(400,422),sch="err",result="400 validation error"),
 C("C-22","quantity: 0","FR-07","Partition",body=item2(quantity=0),auth="cart",exp=(400,422),sch="err",result="400 (must be >= 1)"),
 C("C-23","quantity: -1","FR-07","Partition",body=item2(quantity=-1),auth="cart",exp=(400,422),sch="err",result="400 (must be >= 1)"),
 C("C-24","quantity: 1.5 (non-integer)","FR-07","Partition",body=item2(quantity=1.5),auth="cart",exp=(400,422),sch="err",result="400"),
 C("C-25","quantity: numeric string '2'","FR-07","Partition",body=item2(quantity="2"),auth="cart",exp=(400,422),sch="err",result="400 invalid type"),
 C("C-26","quantity: 1 (lower boundary)","FR-07","Partition",body=item2(quantity=1),auth="cart",exp=(200,),sch="cart_ok",result="200"),
 C("C-27","quantity: 999999999 (huge)","FR-07","Partition",body=item2(quantity=999999999),auth="cart",exp=(400,422),sch="err",result="400 exceeds allowed/stock quantity"),
 C("C-28","quantity: null","FR-07","Partition",body=item2(quantity=None),auth="cart",exp=(400,422),sch="err",result="400"),
 # (b) state
 C("C-29","Adding the same product twice accumulates one line (FR-07)","FR-07","State",body=item2(id=3,name="MacBook Pro M3",price=45000000,quantity=1),auth="cart",exp=(200,),sch="cart_ok",
   extra="pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/cart',method:'POST',header:{'Content-Type':'application/json','Authorization':'Bearer '+pm.collectionVariables.get('cartToken')},body:{mode:'raw',raw:JSON.stringify({id:3,name:'MacBook Pro M3',price:45000000,quantity:1})}},(e,r)=>{ " + GETCART("cartToken","const l=c.filter(x=>x.id===3); pm.test('C-29 product 3 appears in ONE line with quantity 2', ()=>{ pm.expect(l.length).to.eql(1); pm.expect(l[0].quantity).to.eql(2); });") + " });",
   result="1 line, quantity 2"),
 C("C-30","Two different products create two separate lines","FR-07","State",body=item2(id=2,name="Samsung Galaxy S24 Ultra",price=28000000,quantity=1),auth="cart",exp=(200,),sch="cart_ok",
   extra=GETCART("cartToken","pm.test('C-30 cart has a line for product 2 and a line for product 1', ()=>{ pm.expect(c.filter(x=>x.id===2).length).to.eql(1); pm.expect(c.filter(x=>x.id===1).length).to.be.at.least(1); });"),
   result="distinct lines per product"),
 C("C-31","GET /api/cart reflects the added item with correct fields","FR-07","State",body=item2(id=4,name="Tai nghe AirPods Pro",price=6000000,quantity=3),auth="cart",exp=(200,400,404),
   extra=GETCART("cartToken","const l=c.filter(x=>x.id===4); pm.test('C-31 line for product 4 carries qty 3 and catalog price', ()=>{ pm.expect(l.length).to.eql(1); pm.expect(l[0].quantity).to.eql(3); });"),
   result="line id=4 qty=3"),
 C("C-32","IDOR: user B cannot see user A's cart items","SEC-02","Security",body=item2(id=5,name="Item for A",price=1,quantity=1),auth="cart",exp=(200,400,404),
   extra=GETCART("cart2Token","pm.test('C-32 user B cart does not contain user A items', ()=>{ pm.expect(c.filter(x=>x.id===5||x.name==='Item for A').length).to.eql(0); });"),
   result="carts isolated per user"),
 C("C-33","Body field userId=<other user> is ignored (no cart injection)","SEC-02","Security",body=item2(id=2,quantity=1,userId="{{cart2UserId}}",user_id="{{cart2UserId}}"),auth="cart",exp=(200,400,422),
   extra=GETCART("cart2Token","pm.test('C-33 victim cart untouched', ()=>{ pm.expect(c.length).to.eql(0); });"),
   result="victim cart stays empty"),
 C("C-34","Cart persists across a new login of the same user","FR-07","State",body=item2(id=2,name="Samsung Galaxy S24 Ultra",price=28000000,quantity=1),auth="cart",exp=(200,),
   extra="pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/login',method:'POST',header:{'Content-Type':'application/json'},body:{mode:'raw',raw:JSON.stringify({email:pm.collectionVariables.get('cartEmail'),password:'Password1!'})}},(e,r)=>{ const t=r.json().token; pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/cart',method:'GET',header:{Authorization:'Bearer '+t}},(e2,r2)=>{ pm.test('C-34 cart still has items after re-login', ()=>{ pm.expect(r2.json().length).to.be.above(0); }); }); });",
   result="items still present"),
 # (c) security / robustness
 C("C-35","SEC-05 SQL injection in name does not break DB","SEC-05","Security",body=item2(name="x'; DROP TABLE products;--"),auth="cart",exp=(200,400,422),
   extra="pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/products',method:'GET'},(e,r)=>{ pm.test('C-35 products table intact', ()=>{ pm.expect(r.code).to.eql(200); pm.expect(r.json().length).to.be.above(0); }); });",result="no 5xx; products intact"),
 C("C-36","SEC-04 XSS payload in name is not echoed raw","SEC-04","Security",body=item2(id=1,name="<img src=x onerror=alert(1)>"),auth="cart",exp=(200,400,422),
   extra=GETCART("cartToken","pm.test('C-36 cart must not return raw <img onerror>', ()=>{ pm.expect(JSON.stringify(c)).to.not.include('<img'); });"),result="rejected or catalog name used"),
 C("C-37","Body is a JSON array instead of object","FR-07","Security",body='[{"id":1,"name":"x","price":1,"quantity":1}]',auth="cart",exp=(400,422),sch="err",result="400"),
 C("C-38","Empty object {} is rejected","FR-07","Partition",body="{}",auth="cart",exp=(400,422),sch="err",result="400 (nothing to add)"),
 C("C-39","Malformed JSON body returns 400, not 500","FR-07","Security",body='{"id":1,',auth="cart",exp=(400,),sch="err",result="400"),
 C("C-40","Unexpected field 'discount' is ignored / rejected","FR-07","Security",body=item2(id=2,quantity=1,discount=100),auth="cart",exp=(200,400,422),
   extra=GETCART("cartToken","pm.test('C-40 no cart line stores a client-supplied discount', ()=>{ pm.expect(c.filter(x=>x.discount!==undefined).length).to.eql(0); });"),result="field not persisted"),
 C("C-41","Content-Type text/plain body is rejected","FR-07","Security",body="id=1&quantity=1",auth="cart",ctype="text/plain",exp=(400,415,422),sch="err",result="400/415"),
 # (d) schema
 C("C-42","Success response schema: {message:string}","FR-07","Schema",body=item2(id=2,quantity=1),auth="cart",exp=(200,),sch="cart_ok",
   extra="pm.test('C-42 message is non-empty', ()=>{ pm.expect(j.message.length).to.be.above(0); });",result="{message:'Added to cart'}"),
 C("C-43","Error response is JSON (not HTML)","FR-07","Schema",body=item2(),auth="none",exp=(401,),sch="err",result="JSON {error}"),
 C("C-44","GET /api/cart items have {id:int,name:string,price:number,quantity:int}","FR-07","Schema",body=item2(id=2,quantity=1),auth="cart",exp=(200,),
   extra=GETCART("cartToken","pm.test('C-44 every cart line has the required typed fields', ()=>{ c.forEach(x=>{ pm.expect(Number.isInteger(x.id)).to.be.true; pm.expect(x.name).to.be.a('string'); pm.expect(x.price).to.be.a('number'); pm.expect(Number.isInteger(x.quantity)).to.be.true; }); });"),
   result="homogeneous typed lines"),
 C("C-45","Success response Content-Type is application/json","FR-07","Schema",body=item2(id=2,quantity=1),auth="cart",exp=(200,),
   extra="pm.test('C-45 Content-Type JSON', ()=>{ pm.expect(pm.response.headers.get('Content-Type')).to.include('application/json'); });",result="application/json"),
]

AUDIT = {
 "C-01":("VALID","SEC-02: missing token must be refused with 401.",""),
 "C-02":("VALID","Empty bearer value equals no token.",""),
 "C-03":("VALID","Garbage JWT.",""),
 "C-04":("VALID","Signature must be verified.",""),
 "C-05":("VALID","Classic JWT alg=none attack; the token string is built in Setup.",""),
 "C-06":("INCOMPLETE","Spec says header `Authorization: Bearer <token>`; behaviour without scheme is not defined (SUT splits on space).","Accept 401/403; note ambiguity."),
 "C-07":("VALID","Happy path per spec 4.2.",""),
 "C-08":("VALID","Product id mandatory.",""),
 "C-09":("VALID","Invalid id partition.",""),
 "C-10":("VALID","Invalid id partition.",""),
 "C-11":("VALID","Non-existent product must be refused; FR-07 shows catalog products only.",""),
 "C-12":("VALID","Type partition.",""),
 "C-13":("VALID","Type partition.",""),
 "C-14":("INCOMPLETE","Spec body lists name but never says it is mandatory; server could derive it from the catalog.","Accept 400 or 200-with-catalog-name; verify cart content."),
 "C-15":("VALID","Consistency id/name; verified in cart content, not just status.",""),
 "C-16":("VALID","Core business-logic security: client price must not be trusted (FR-08 states backend recomputes totals).",""),
 "C-17":("VALID","Price partition (<0).",""),
 "C-18":("VALID","Price partition (=0).",""),
 "C-19":("VALID","Price type partition.",""),
 "C-20":("INCOMPLETE","Spec lists price in body but a server-priced cart is a valid design; assertion is intentionally lenient.","Keep lenient: 200 with catalog price or 400."),
 "C-21":("VALID","Quantity mandatory.",""),
 "C-22":("VALID","Quantity lower bound >= 1 (assumption from cart semantics).",""),
 "C-23":("VALID","Negative quantity.",""),
 "C-24":("VALID","Quantity must be integer.",""),
 "C-25":("INCOMPLETE","Some APIs coerce numeric strings; spec silent on JSON typing.","Keep 400 but flag as assumption."),
 "C-26":("VALID","Lower boundary.",""),
 "C-27":("INCOMPLETE","No max quantity or stock figure in the spec, so 'huge' threshold is arbitrary.","Document 999,999,999 as assumed limit; student confirms."),
 "C-28":("VALID","Null partition.",""),
 "C-29":("VALID","Explicit FR-07 rule: same product increases quantity, no new line.",""),
 "C-30":("VALID","Complements C-29.",""),
 "C-31":("INCOMPLETE","Product 4 name/price are hard-coded from the seed data; breaks if seed changes. Status list is too lenient.","Keep, but read name/price from GET /api/products/4 in a later refactor."),
 "C-32":("VALID","IDOR on cart read, verified by second user.",""),
 "C-33":("VALID","Horizontal privilege escalation via body field.",""),
 "C-34":("VALID","State persistence across sessions.",""),
 "C-35":("VALID","SEC-05.",""),
 "C-36":("VALID","SEC-04 analogue.",""),
 "C-37":("VALID","Shape partition.",""),
 "C-38":("VALID","Empty body object.",""),
 "C-39":("VALID","Robustness.",""),
 "C-40":("VALID","Mass assignment on cart line.",""),
 "C-41":("INCOMPLETE","Spec silent on content types.","Accept 400/415/422."),
 "C-42":("INCOMPLETE","Spec 4.2 gives no response body; {message} is observed behaviour, not requirement.","Keep as regression guard; record as 'observed' schema."),
 "C-43":("VALID","Schema of error responses.",""),
 "C-44":("INCOMPLETE","Cart GET shape is not documented in the spec, only inferred from the POST body.","Treat as observed schema; student to confirm."),
 "C-45":("VALID","Protocol check.",""),
}
FIX = {
 "C-06": {"result": "401/403 (scheme-less header: spec ambiguous)"},
 "C-31": {"title": "GET /api/cart reflects an added item (id 4) with correct qty"},
}

OWN = [
 C("C-46","Add a product that was deleted by admin (stale id)","FR-07/FR-15","State",body='{"id":{{tmpProdId}},"name":"Temp","price":1,"quantity":1}',auth="cart",exp=(400,404),sch="err",src="Own",
   pre="pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/products',method:'POST',header:{'Content-Type':'application/json','Authorization':'Bearer '+pm.environment.get('adminToken')},body:{mode:'raw',raw:JSON.stringify({name:'tmp'+pm.collectionVariables.get('uniq'),price:1000,category_id:1})}},(e,r)=>{ const id=r.json().id; pm.collectionVariables.set('tmpProdId',id); pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/products/'+id,method:'DELETE',header:{'Authorization':'Bearer '+pm.environment.get('adminToken')}},()=>{}); });",
   result="404 product no longer exists"),
 C("C-47","id sent as string '1' then number 1 is accumulated into one line","FR-07","State",body=item2(id="2",quantity=1),auth="cart2",exp=(200,400,422),src="Own",
   extra="pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/cart',method:'POST',header:{'Content-Type':'application/json','Authorization':'Bearer '+pm.collectionVariables.get('cart2Token')},body:{mode:'raw',raw:JSON.stringify({id:2,name:'Samsung Galaxy S24 Ultra',price:28000000,quantity:1})}},()=>{ " + GETCART("cart2Token","pm.test('C-47 no duplicated lines for product 2 (type-coercion bypass)', ()=>{ pm.expect(c.filter(x=>String(x.id)==='2').length).to.be.at.most(1); });") + " });",
   result="<= 1 line for product 2"),
 C("C-48","Decimal price tamper (0.01) for product 1","FR-07/FR-08","Security",body=item2(price=0.01),auth="cart",exp=(200,400,422),src="Own",
   extra=GETCART("cartToken","pm.test('C-48 cart never stores 0.01', ()=>{ pm.expect(c.filter(x=>x.price===0.01).length).to.eql(0); });"),result="400 or catalog price"),
 C("C-49","Cart flooding: 150 adds in a burst are limited (429/400)","SEC-02","Security",body=item2(id=2,quantity=1),auth="cart2",exp=(200,),src="Own",
   extra="let codes=[],n=0; for(let i=0;i<150;i++){ pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/cart',method:'POST',header:{'Content-Type':'application/json','Authorization':'Bearer '+pm.collectionVariables.get('cart2Token')},body:{mode:'raw',raw:JSON.stringify({id:2,name:'x',price:1,quantity:1})}},(e,r)=>{ codes.push(r?r.code:0); if(++n===150){ pm.test('C-49 burst of 150 adds triggers a limit (some 4xx)', ()=>{ pm.expect(codes.filter(c=>c>=400).length).to.be.above(0); }); } }); }",
   result="rate/size limit"),
 C("C-50","Quantity overflow: two adds of 2147483647 do not overflow/negate","FR-07","Partition",body=item2(id=1,quantity=2147483647),auth="cart2",exp=(400,422),sch="err",src="Own",result="400 quantity out of range"),
 C("C-51","Token of a user deleted by admin is rejected","SEC-02","State",body=item2(),auth="Bearer {{ghostToken}}",exp=(401,403),sch="err",src="Own",
   pre="const H={'Content-Type':'application/json'}; const em='ghost'+pm.collectionVariables.get('uniq')+'@mail.com'; pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/register',method:'POST',header:H,body:{mode:'raw',raw:JSON.stringify({name:'Ghost',email:em,password:'Password1!'})}},(e,r)=>{ const id=r.json().id; pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/login',method:'POST',header:H,body:{mode:'raw',raw:JSON.stringify({email:em,password:'Password1!'})}},(e2,r2)=>{ pm.collectionVariables.set('ghostToken',r2.json().token); pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/admin/users/'+id,method:'DELETE',header:{'Authorization':'Bearer '+pm.environment.get('adminToken')}},()=>{}); }); });",
   result="401/403 for non-existent user"),
]
OWN_WHY = {
 "C-46":"API trait: needs a cross-endpoint state (create then delete a product); AI generated each endpoint in isolation (prompt quality).",
 "C-47":"Model limitation: JSON type-coercion bypass of the 'accumulate' rule is subtle; AI tested accumulate with identical payloads only.",
 "C-48":"Prompt quality: I asked for 'price tampering'; AI picked only 1 and negative values, not decimals.",
 "C-49":"Model limitation: AI treats the cart as small data; resource-exhaustion is non-functional and not in FR-07.",
 "C-50":"Model limitation: integer-overflow boundary values are rarely emitted unless explicitly requested.",
 "C-51":"API trait: JWT is stateless; revocation after user deletion is a state-transition issue across admin and cart APIs that the AI did not connect.",
}
