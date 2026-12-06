from tclib import tc, jb

U = "/api/register"
def reg(name="Nguyen Van A", email="{{uniq}}@mail.com", pw="Password1!", **kw):
    d = {}
    if name is not None: d["name"] = name
    if email is not None: d["email"] = email
    if pw is not None: d["password"] = pw
    d.update(kw)
    return jb(d)

def LOGIN(em, pw, check):
    return ("pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/login',method:'POST',header:{'Content-Type':'application/json','X-Student-Id':pm.environment.get('studentId')},"
            "body:{mode:'raw',raw:JSON.stringify({email:%s,password:%s})}},(e,r)=>{ const l=(r&&r.code===200)?r.json():null; %s });" % (em, pw, check))

R = lambda *a, **k: tc(*a, "POST", U, **k)
GEN = [
 # (a) domain partitions
 R("R-01","Valid registration with typical data","FR-01","Partition",body=reg(),exp=(200,),sch="reg_ok",result="200 {message:'User registered successfully', id:int}"),
 R("R-02","Name: minimum length (1 char)","FR-01","Partition",body=reg(name="A"),exp=(200,),sch="reg_ok",result="200 accepted"),
 R("R-03","Name: Vietnamese Unicode characters","FR-01","Partition",body=reg(name="Nguyễn Thị Hồng Ánh"),exp=(200,),sch="reg_ok",result="200 accepted, name stored intact"),
 R("R-04","Name: 255 characters (upper boundary)","FR-01","Partition",body=reg(name="A"*255),exp=(200,),sch="reg_ok",result="200 accepted"),
 R("R-05","Name: empty string","FR-01","Partition",body=reg(name=""),exp=(400,422),sch="err",result="400 validation error (name required)"),
 R("R-06","Name: missing field","FR-01","Partition",body=reg(name=None),exp=(400,422),sch="err",result="400 validation error"),
 R("R-07","Name: whitespace only","FR-01","Partition",body=reg(name="     "),exp=(400,422),sch="err",result="400 validation error"),
 R("R-08","Email: missing field","FR-01","Partition",body=reg(email=None),exp=(400,422),sch="err",result="400 validation error"),
 R("R-09","Email: empty string","FR-01","Partition",body=reg(email=""),exp=(400,422),sch="err",result="400 validation error"),
 R("R-10","Email: no '@' symbol","FR-01","Partition",body=reg(email="userdomain.com"),exp=(400,422),sch="err",result="400 invalid email format"),
 R("R-11","Email: no domain part ('a@')","FR-01","Partition",body=reg(email="a@"),exp=(400,422),sch="err",result="400 invalid email format"),
 R("R-12","Email: no TLD ('a@b')","FR-01","Partition",body=reg(email="a@b"),exp=(400,422),sch="err",result="400 invalid email format"),
 R("R-13","Email: contains spaces","FR-01","Partition",body=reg(email="us er@mail.com"),exp=(400,422),sch="err",result="400 invalid email format"),
 R("R-14","Password: missing field","FR-01","Partition",body=reg(pw=None),exp=(400,422),sch="err",result="400 validation error"),
 R("R-15","Password: empty string","FR-01","Partition",body=reg(pw=""),exp=(400,422),sch="err",result="400 validation error"),
 R("R-16","Password: 7 chars with all classes (below min length)","FR-01","Partition",body=reg(pw="Abcde1!"),exp=(400,422),sch="err",result="400 password too short (min 8)"),
 R("R-17","Password: exactly 8 chars with all classes (boundary)","FR-01","Partition",body=reg(pw="Abcdef1!"),exp=(200,),sch="reg_ok",result="200 accepted"),
 R("R-18","Password: no uppercase","FR-01","Partition",body=reg(pw="password1!"),exp=(400,422),sch="err",result="400 weak password"),
 R("R-19","Password: no lowercase","FR-01","Partition",body=reg(pw="PASSWORD1!"),exp=(400,422),sch="err",result="400 weak password"),
 R("R-20","Password: no digit","FR-01","Partition",body=reg(pw="Password!!"),exp=(400,422),sch="err",result="400 weak password"),
 R("R-21","Password: no special character","FR-01","Partition",body=reg(pw="Password12"),exp=(400,422),sch="err",result="400 weak password"),
 R("R-22","Password: special char outside allowed set (#)","FR-01","Partition",body=reg(pw="Password1#"),exp=(400,422),sch="err",result="400 (only @ $ ! % * ? & are special chars)"),
 # (b) state / duplicate behaviour
 R("R-23","Duplicate email (exact same email) is rejected","FR-01","State",body=reg(email="dup_{{uniq}}@mail.com"),exp=(200,),sch="reg_ok",
   extra="pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/register',method:'POST',header:{'Content-Type':'application/json','X-Student-Id':pm.environment.get('studentId')},body:{mode:'raw',raw:JSON.stringify({name:'Dup',email:'dup_'+pm.collectionVariables.get('uniq')+'@mail.com',password:'Password1!'})}},(e,r)=>{ pm.test('R-23 second registration with same email rejected (400/409)', ()=>{ pm.expect([400,409]).to.include(r.code); }); });",
   result="1st call 200; 2nd call with same email -> 400/409"),
 R("R-24","Duplicate email differing only by case is rejected","FR-01","State",body=reg(email="Case_{{uniq}}@mail.com"),exp=(200,),sch="reg_ok",
   extra="pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/register',method:'POST',header:{'Content-Type':'application/json','X-Student-Id':pm.environment.get('studentId')},body:{mode:'raw',raw:JSON.stringify({name:'Dup',email:'CASE_'+pm.collectionVariables.get('uniq')+'@MAIL.COM',password:'Password1!'})}},(e,r)=>{ pm.test('R-24 case-variant duplicate rejected (400/409)', ()=>{ pm.expect([400,409]).to.include(r.code); }); });",
   result="2nd call (upper-case variant) -> 400/409"),
 R("R-25","Seeded email (admin@eshop.com) cannot be registered again","FR-01","State",body=reg(email="admin@eshop.com"),exp=(400,409),sch="err",result="400/409 email already exists"),
 R("R-26","Registered user can log in immediately","FR-01","State",body=reg(email="login_{{uniq}}@mail.com"),exp=(200,),sch="reg_ok",
   extra=LOGIN("'login_'+pm.collectionVariables.get('uniq')+'@mail.com'","'Password1!'","pm.test('R-26 login with new account returns 200 + token', ()=>{ pm.expect(r.code).to.eql(200); pm.expect(l.token).to.be.a('string'); });"),
   result="register 200, login 200 with JWT"),
 R("R-27","Registered profile data matches input (GET /api/users/me)","FR-01","State",body=reg(name="State Check",email="me_{{uniq}}@mail.com"),exp=(200,),sch="reg_ok",
   extra=LOGIN("'me_'+pm.collectionVariables.get('uniq')+'@mail.com'","'Password1!'","pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/users/me',method:'GET',header:{Authorization:'Bearer '+l.token}},(e2,r2)=>{ const u=r2.json(); pm.test('R-27 stored name/email equal input', ()=>{ pm.expect(u.name).to.eql('State Check'); pm.expect(u.email).to.eql('me_'+pm.collectionVariables.get('uniq')+'@mail.com'); }); });"),
   result="name/email persisted exactly"),
 R("R-28","Mismatched confirm-password is rejected (FR-01)","FR-01","State",body=reg(confirmPassword="Different1!"),exp=(400,422),sch="err",result="400 passwords do not match"),
 R("R-29","Two registrations return different ids","FR-01","State",body=reg(email="id1_{{uniq}}@mail.com"),exp=(200,),sch="reg_ok",
   extra="const id1=j&&j.id; pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/register',method:'POST',header:{'Content-Type':'application/json','X-Student-Id':pm.environment.get('studentId')},body:{mode:'raw',raw:JSON.stringify({name:'B',email:'id2_'+pm.collectionVariables.get('uniq')+'@mail.com',password:'Password1!'})}},(e,r)=>{ pm.test('R-29 ids are unique and increasing', ()=>{ pm.expect(r.json().id).to.be.above(id1); }); });",
   result="second id > first id"),
 # (c) security
 R("R-30","SEC-05 SQL injection in email (tautology)","SEC-05","Security",body=reg(email="a' OR '1'='1"),exp=(400,422),sch="err",result="400 invalid email; no SQL error"),
 R("R-31","SEC-05 SQL injection in name (DROP TABLE) does not break DB","SEC-05","Security",body=reg(name="x'); DROP TABLE users;--"),exp=(200,400,422),
   extra="pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/login',method:'POST',header:{'Content-Type':'application/json'},body:{mode:'raw',raw:JSON.stringify({email:'admin@eshop.com',password:'Admin123!'})}},(e,r)=>{ pm.test('R-31 users table still intact (admin login 200)', ()=>{ pm.expect(r.code).to.eql(200); }); });",
   result="no 500; users table intact (parameterized query)"),
 R("R-32","SEC-04 XSS payload in name is rejected or sanitised","SEC-04","Security",body=reg(name="<script>alert(1)</script>",email="xss_{{uniq}}@mail.com"),exp=(200,400,422),
   extra=LOGIN("'xss_'+pm.collectionVariables.get('uniq')+'@mail.com'","'Password1!'","if(l){ pm.test('R-32 stored name must not contain raw <script>', ()=>{ pm.expect(l.user.name).to.not.include('<script>'); }); }"),
   result="rejected (400) or stored sanitised/escaped"),
 R("R-33","SEC-06 mass assignment: role=admin ignored","SEC-06","Security",body=reg(email="mass_{{uniq}}@mail.com",role="admin"),exp=(200,400,422),
   extra=LOGIN("'mass_'+pm.collectionVariables.get('uniq')+'@mail.com'","'Password1!'","if(l){ pm.test('R-33 new account role must be user', ()=>{ pm.expect(l.user.role).to.eql('user'); }); }"),
   result="role is 'user' (field ignored) or request rejected"),
 R("R-34","Mass assignment: client-supplied id ignored","SEC-06","Security",body=reg(email="mid_{{uniq}}@mail.com",id=1),exp=(200,400,422),
   extra="pm.test('R-34 returned id is not the injected id 1', ()=>{ if(j&&j.id!==undefined) pm.expect(j.id).to.not.eql(1); });",result="server-generated id, not 1"),
 R("R-35","SEC-01 password is not stored/returned in plaintext","SEC-01","Security",body=reg(email="pw_{{uniq}}@mail.com"),exp=(200,),sch="reg_ok",
   extra=LOGIN("'pw_'+pm.collectionVariables.get('uniq')+'@mail.com'","'Password1!'","pm.test('R-35 login payload does not expose plaintext password', ()=>{ pm.expect(l.user.password).to.not.eql('Password1!'); });"),
   result="user.password absent or hashed"),
 R("R-36","Response does not leak password/other fields","SEC-01","Security",body=reg(email="leak_{{uniq}}@mail.com"),exp=(200,),
   extra="pm.test('R-36 body has no password/role/token', ()=>{ pm.expect(JSON.stringify(j)).to.not.match(/password|role|token/i); });",result="only message + id"),
 R("R-37","Brute-force / flooding: 30 rapid registrations are throttled (429)","SEC-02","Security",body=reg(email="bf_{{uniq}}@mail.com"),exp=(200,),
   extra="let codes=[],n=0; for(let i=0;i<30;i++){ pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/register',method:'POST',header:{'Content-Type':'application/json','X-Student-Id':pm.environment.get('studentId')},body:{mode:'raw',raw:JSON.stringify({name:'bf',email:'bf'+i+'_'+pm.collectionVariables.get('uniq')+'@mail.com',password:'Password1!'})}},(e,r)=>{ codes.push(r?r.code:0); if(++n===30){ pm.test('R-37 at least one 429 in 30 rapid requests', ()=>{ pm.expect(codes).to.include(429); }); } }); }",
   result="rate limiting (429) kicks in"),
 R("R-38","Malformed JSON body returns 400, not 500","SEC-05","Security",body='{"name": "A", "email": ',exp=(400,),sch="err",result="400 JSON parse error"),
 R("R-39","Missing request body returns 400, not 500 with stack trace","SEC-05","Security",body=None,exp=(400,422),sch="err",result="400 validation error, no stack trace"),
 R("R-40","Wrong Content-Type (text/plain) is rejected","SEC-05","Security",body="name=A&email=a@b.com&password=Password1!",ctype="text/plain",exp=(400,415,422),sch="err",result="400/415"),
 R("R-41","Type confusion: numeric password","FR-01","Security",body='{"name":"A","email":"num_{{uniq}}@mail.com","password":12345678}',exp=(400,422),sch="err",result="400 invalid type"),
 R("R-42","Type confusion: array as email","FR-01","Security",body='{"name":"A","email":["a@b.com"],"password":"Password1!"}',exp=(400,422),sch="err",result="400 invalid type"),
 R("R-43","Null values for all fields","FR-01","Security",body='{"name":null,"email":null,"password":null}',exp=(400,422),sch="err",result="400 validation error"),
 # (d) schema
 R("R-44","Success response schema matches spec exactly","FR-01","Schema",body=reg(email="sch_{{uniq}}@mail.com"),exp=(200,),sch="reg_ok",
   extra="pm.test('R-44 message text per spec', ()=>{ pm.expect(j.message).to.eql('User registered successfully'); });",result="{message:'User registered successfully', id:int}"),
 R("R-45","Success response Content-Type is application/json","FR-01","Schema",body=reg(email="ct_{{uniq}}@mail.com"),exp=(200,),
   extra="pm.test('R-45 Content-Type JSON', ()=>{ pm.expect(pm.response.headers.get('Content-Type')).to.include('application/json'); });",result="Content-Type: application/json"),
 R("R-46","Error response has JSON schema (no HTML)","FR-01","Schema",body=reg(email=""),exp=(400,422),sch="err",result="JSON {error|message}"),
]

# human-audit (PROPOSED by agent, student must confirm). label: V=VALID I=INVALID C=INCOMPLETE
AUDIT = {
 "R-01":("VALID","Matches API spec 1.1 happy path; 200 + exact body shape.",""),
 "R-02":("INCOMPLETE","FR-01 gives no minimum name length, so expected 200 is an assumption.","Keep as exploratory; mark expected as 'not specified' and treat 200 as the SUT's de-facto rule."),
 "R-03":("VALID","Vietnamese names are the target market; UTF-8 must survive round-trip.",""),
 "R-04":("INCOMPLETE","No max name length in FR-01 (255 is only defined for product name, FR-15). Boundary borrowed from another FR.","Re-label as assumption; add 256-char TC only if spec confirms a limit."),
 "R-05":("VALID","FR-01: name is mandatory.",""),
 "R-06":("VALID","FR-01: name is mandatory.",""),
 "R-07":("VALID","Whitespace-only is semantically empty; a valid equivalence class for 'required'.",""),
 "R-08":("VALID","Email mandatory.",""),
 "R-09":("VALID","Email mandatory.",""),
 "R-10":("VALID","Invalid-format class 'missing @'.",""),
 "R-11":("VALID","Invalid-format class 'empty domain'.",""),
 "R-12":("INCOMPLETE","'a@b' is technically valid per RFC 5321 (intranet host); FR-01 only says `user@domain.com` format.","Keep 400 but note the ambiguity; student decides if TLD is mandatory."),
 "R-13":("VALID","Spaces are never valid in an addr-spec.",""),
 "R-14":("VALID","Password mandatory.",""),
 "R-15":("VALID","Password mandatory.",""),
 "R-16":("VALID","Boundary below min length (8) with all other rules satisfied - isolates the length rule.",""),
 "R-17":("VALID","Boundary at min length with all classes.",""),
 "R-18":("VALID","FR-01: at least 1 uppercase.",""),
 "R-19":("VALID","FR-01: at least 1 lowercase.",""),
 "R-20":("VALID","FR-01: at least 1 digit.",""),
 "R-21":("VALID","FR-01: at least 1 special character.",""),
 "R-22":("INCOMPLETE","Spec lists allowed specials (@ $ ! % * ? &) but does not say whether other specials are forbidden or just don't count. 'Password1#' lacks an allowed special, so it fails the 'at least one' rule either way - OK - but the reasoning in the title is wrong.","Retitle: 'special char present but none from the allowed set'. Expected stays 400."),
 "R-23":("VALID","FR-01: email must be unique. Uses two calls (state).",""),
 "R-24":("INCOMPLETE","Spec says 'unique' but not case-insensitive. Reasonable rule (RFC: domain case-insensitive) but an assumption.","Keep; flag as requirement clarification in report."),
 "R-25":("VALID","Uniqueness must also cover seeded accounts; takeover risk.",""),
 "R-26":("VALID","FR-02 login depends on registration; end-to-end state check.",""),
 "R-27":("VALID","Round-trip persistence check using GET /api/users/me.",""),
 "R-28":("INVALID","confirmPassword is a UI-form field (FR-01 UI); POST /api/register spec 1.1 has no such field, so an API-level 400 is not required.","Change to a UI TC (out of scope) or drop; replaced by extra-field acceptance behaviour in R-34."),
 "R-29":("VALID","Auto-increment ids must be unique.",""),
 "R-30":("VALID","SEC-05; tautology string is invalid email anyway.",""),
 "R-31":("VALID","SEC-05; verifies DB integrity afterwards, not just status.",""),
 "R-32":("VALID","SEC-04 is about UI escaping, but API must not store executable markup unsanitised; accepts 200 only if sanitised.",""),
 "R-33":("VALID","SEC-06 analogue for register; verified via login role.",""),
 "R-34":("VALID","Mass assignment of primary key.",""),
 "R-35":("VALID","SEC-01.",""),
 "R-36":("VALID","Information disclosure on response.",""),
 "R-37":("INCOMPLETE","Spec defines no rate limit; 429 is a hardening expectation, not a stated requirement. Also leaves 30 junk users.","Keep as security-hardening probe (severity Low); clean-up of users is not possible via API."),
 "R-38":("VALID","Robustness: malformed input must not yield 500.",""),
 "R-39":("VALID","Robustness; related to stack-trace leakage.",""),
 "R-40":("INCOMPLETE","Spec says body is JSON but does not define behaviour for other content types; 415 vs 400 both defensible.","Accept 400/415/422."),
 "R-41":("VALID","Type partition for password.",""),
 "R-42":("VALID","Type partition for email.",""),
 "R-43":("VALID","Null partition.",""),
 "R-44":("VALID","Schema exactly per spec 1.1.",""),
 "R-45":("VALID","Schema/protocol check.",""),
 "R-46":("INCOMPLETE","Spec defines no error-body schema.","Define expectation as 'JSON with error or message string' (done in test script)."),
}
# corrections applied to the executed TC after the audit (title / expected overrides)
FIX = {
 "R-22": {"title": "Password: special char present but none from allowed set (#)"},
 "R-28": {"title": "Extra field confirmPassword mismatch (UI-only field) - API behaviour", "exp": [200, 400, 422], "result": "No requirement at API level; recorded as observation"},
 "R-12": {"result": "400 invalid email (ambiguous: RFC allows a@b)"},
}

OWN = [
 R("R-47","Email with trailing whitespace bypasses uniqueness of seeded user","FR-01/SEC-02","Security",body=reg(email="test@eshop.com "),exp=(400,409,422),sch="err",src="Own",result="400/409/422 (normalised duplicate or invalid email)"),
 R("R-48","Email local-part > 64 chars (RFC 5321 limit)","FR-01","Partition",body=reg(email="a"*65+"@mail.com"),exp=(400,422),sch="err",src="Own",result="400 invalid email"),
 R("R-49","Null byte (\\u0000) in name","SEC-05","Security",body='{"name":"A\\u0000B","email":"nb_{{uniq}}@mail.com","password":"Password1!"}',exp=(200,400,422),src="Own",
   extra="pm.test('R-49 no 5xx on null byte', ()=>{ pm.expect(pm.response.code).to.be.below(500); });",result="no 5xx"),
 R("R-50","GET /api/users/me after registration does not expose password","SEC-01","Security",body=reg(email="exp_{{uniq}}@mail.com"),exp=(200,),sch="reg_ok",src="Own",
   extra=LOGIN("'exp_'+pm.collectionVariables.get('uniq')+'@mail.com'","'Password1!'","pm.sendRequest({url:pm.environment.get('baseUrl')+'/api/users/me',method:'GET',header:{Authorization:'Bearer '+l.token}},(e2,r2)=>{ pm.test('R-50 /users/me has no password field', ()=>{ pm.expect(r2.json()).to.not.have.property('password'); }); });"),
   result="password never returned"),
 R("R-51","__proto__ / prototype-pollution key in body","SEC-06","Security",body='{"name":"A","email":"pp_{{uniq}}@mail.com","password":"Password1!","__proto__":{"role":"admin"}}',exp=(200,400,422),src="Own",
   extra=LOGIN("'pp_'+pm.collectionVariables.get('uniq')+'@mail.com'","'Password1!'","if(l){ pm.test('R-51 role still user', ()=>{ pm.expect(l.user.role).to.eql('user'); }); }"),result="role == user"),
 R("R-52","Oversized payload: 1 MB name is rejected","SEC-02","Security",body="{}",exp=(400,413,422),src="Own",
   pre="pm.request.body.update({mode:'raw',raw:JSON.stringify({name:'A'.repeat(1000000),email:'big_'+pm.collectionVariables.get('uniq')+'@mail.com',password:'Password1!'})});",
   sch="err",result="413/400 - oversized input rejected"),
]
OWN_WHY = {
 "R-47":"API trait: needs knowledge that seeded accounts exist and emails are used as keys; my prompts did not mention whitespace normalisation (prompt quality).",
 "R-48":"Model limitation: AI only checked 'looks like an email'; RFC length sub-limits are rarely generated.",
 "R-49":"Model limitation / API trait: control characters are an unusual partition; AI stayed with printable inputs.",
 "R-50":"Prompt quality: I asked for register-only checks; the leakage appears in a second endpoint reached after registering.",
 "R-51":"Model limitation: JS-specific prototype pollution is stack-specific (Express/Node) and was not in the prompt context.",
 "R-52":"Prompt quality: no non-functional/size partitions were requested.",
}
