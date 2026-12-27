"""Portable Research Lab. Standard library, Python 3.11+."""
import argparse, json, re, shutil, sys, tomllib, uuid, math
from pathlib import Path
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/"tools"))
import rh

need,read,save,fields=rh.need,rh.read,rh.save,rh.fields
ROLES="orchestrator literature ideation designer engineer analyst verifier writer reviewer".split()
STAGES="correctness learnability pilot formal generalization".split()
KINDS={
"paper":"title source access question",
"hypothesis":"topic state statement scope",
"protocol":"hyp stage study effect controls independence uncertainty selection failure_rule",
"failure":"protocol arm seed reason cost lesson file",
"evidence":"origin scope locator file",
"stage":"protocol outcome evidence uncertainty leakage fairness training evaluation failures",
"claim":"category text scope",
"decision":"subject choice rationale authority",
"lesson":"context failure remedy",
"story":"question gap insight mechanism results paragraphs claims",
"revision":"story approval file claims coverage consistency changes",
"review":"task session findings severity file",
"verification":"task session findings file",
"search":"query date database coverage stop",
}
EXTRA="method formula figures experiment conclusion mechanism conditions contribution baseline limitation reuse".split()
TRANS={"":["PROPOSED"],"PROPOSED":["TESTABLE"],"TESTABLE":["PILOT","INCONCLUSIVE"],
"PILOT":["INCONCLUSIVE","SUPPORTED","CONTRADICTED"],"SUPPORTED":["TESTABLE","INCONCLUSIVE"],
"CONTRADICTED":["TESTABLE","INCONCLUSIVE"],"INCONCLUSIVE":["TESTABLE","PILOT"]}
SLOTS="records inbox evidence studies tasks papers manuscripts reviews".split()
def now():return datetime.now(timezone.utc).isoformat()
def ident(x):
    need(isinstance(x,str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,63}",x),"ID 仅英文开头、数字、短横线或下划线")
    return x
def sha(x):
    return rh.digest(rh.encode(x).encode())
def safe(base,rel):
    f=(base/rel).resolve()
    need(f.is_relative_to(base.resolve()) and f!=base.resolve() and not Path(rel).is_absolute() and ".." not in Path(rel).parts,"路径越界")
    return f
def fingerprint(f):
    need(f.is_file() and f.stat().st_size>0,"缺失或空文件 "+f.name)
    with f.open("rb") as src:return rh.hashlib.file_digest(src,"sha256").hexdigest()
def roleinfo(k):
    need(k in ROLES,"角色")
    x=tomllib.loads((ROOT/".codex/agents"/(k+".toml")).read_text(encoding="utf8"))
    need(x["name"]==k and x["model_reasoning_effort"] in ("medium","high"),"角色配置")
    fields(x,"description developer_instructions")
    return x
def create(dst,source):
    dst=dst.resolve()
    need(not dst.exists() and ROOT not in dst.parents,"使用工作区外全新目录")
    if source:
        source=source.resolve()
        need(source.is_dir() and source not in dst.parents,"请将研究目录放在源码目录之外")
    dst.mkdir(parents=True)
    # Static distribution manifest. Never clone the source study.
    files=["lab.py","README.md","AGENTS.md","workflow.md","tools/rh.py","tools/paired-guide.md",
           "tools/reading-card.md","tools/UCL-LICENSE.txt","tools/rl-card.json",".agents/skills/research-gates/SKILL.md"]
    files+=[".codex/agents/"+k+".toml" for k in ROLES]
    for name in files:
        src=safe(ROOT,name)
        target=dst/name
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,target)
    bootstrap(dst,source)
def bootstrap(d,src):
    for folder in SLOTS:(d/folder).mkdir()
    save(d/"project.json",dict(schema=1,project_id=uuid.uuid4().hex,source=str(src) if src else None,created=now()))
    templates={k:dict(kind=k,id="",**dict.fromkeys(v.split(),"")) for k,v in KINDS.items()}
    for k,v in {"hypothesis":"prediction falsifier reason result approval verification","decision":"receipt",
                "stage":"independent_set interval_method","claim":"approval counterevidence",
                "revision":"paragraph_check technical_check"}.items():
        templates[k].update(dict.fromkeys(v.split(),""))
    templates["paper"].update(dict.fromkeys(EXTRA,""))
    templates["claim"].update(refs=[],verifications={})
    templates["stage"].update(evidence=[],failure_ids=[],low=None,high=None)
    templates["story"].update(paragraphs=[],claims=[])
    templates["revision"].update(claims=[])
    for k in ("review","verification"):templates[k]["fresh"]=False
    save(d/"inbox"/"templates.json",templates)
def bykind(db,k):
    return [r for r in db.values() if r["kind"]==k]
def ref(db,id,k):
    need(id in db and db[id]["kind"] in k.split(),"缺少 "+k+" "+str(id))
    return db[id]
def many(db,ids,k):
    need(isinstance(ids,list) and ids and len(set(ids))==len(ids),"需非空且唯一的 ID 列表")
    return [ref(db,i,k) for i in ids]
def cite(db,ids,formal=False):
    for e in many(db,ids,"paper evidence stage verification"):
        k=e["kind"]
        if k=="paper":need(e["access"]=="full","摘要不可作证")
        if k=="stage" and formal:need(e["formal"],"仅限条件观察")
        if k=="evidence" and formal:need(e["origin"] in ("theory","external"),"实验结论需正式阶段")
        if k=="verification" and formal:need(False,"复核意见不可单独作直接证据")
def approval(db,r,subject):
    a=ref(db,r["approval"],"decision")
    need(a["authority"]=="author" and a["subject"]==subject and a["choice"]=="approve","缺作者确认")
def independent(db,r,s):
    v=ref(db,r["verification"],"verification")
    receipt=read(ROOT/"tasks"/(v["task"]+".json"))
    need(receipt["inputs"]==[s["protocol"]] and receipt["utc"]>=s["utc"],"须在阶段封存后独立复核该协议")
def stage_ok(db,h,stage):
    return any(x["outcome"]=="pass" and ref(db,x["protocol"],"protocol")["stage"]==stage and db[x["protocol"]]["hyp"]==h for x in bykind(db,"stage"))
def check_record(db,r,replay=False):
    k=r["kind"]; ident(r["id"])
    need(k in KINDS and r["id"].casefold() not in {i.casefold() for i in db},"类型或重复 ID")
    fields(r,KINDS[k].replace(" claims","").replace(" paragraphs","").replace(" evidence",""))
    need(not any(i in r for i in ["hash","utc","prev","artifact_sha","formal","snapshot","binding","packet_sha"]),"保留字段")
    if "file" in r:
        need(Path(r["file"]).parts[0] in ("evidence","papers","reviews","manuscripts"),"仅引用工作区材料")
        r["artifact_sha"]=fingerprint(safe(ROOT,r["file"]))
    if k=="paper":
        need(r["access"] in ("full","abstract","metadata","partial"),"access")
        if r["access"]=="full":fields(r," ".join(EXTRA))
    elif k=="hypothesis":
        old=[x for x in bykind(db,k) if x["topic"]==r["topic"]]
        prev=old[-1]["state"] if old else ""
        need(r["state"] in TRANS[prev],"非法假设迁移")
        if old:
            need(r["statement"]==old[-1]["statement"],"改命题须另起 topic")
        if r["state"]=="TESTABLE":fields(r,"prediction falsifier")
        if r["state"]=="INCONCLUSIVE":fields(r,"reason")
        if r["state"] in ("SUPPORTED","CONTRADICTED"):
            s=ref(db,r["result"],"stage")
            need(s["formal"] and db[s["protocol"]]["hyp"]==old[-1]["id"],"缺本轮正式证据")
            independent(db,r,s)
            approval(db,r,r["id"])
            fields(r,"reason")
    elif k=="protocol":
        h=ref(db,r["hyp"],"hypothesis")
        need(h["state"]=="PILOT" and [x for x in bykind(db,"hypothesis") if x["topic"]==h["topic"]][-1]==h,"先登记当前 PILOT")
        n=STAGES.index(r["stage"])
        if n:need(stage_ok(db,h["id"],STAGES[n-1]),"前级未通过")
        need(not any(x["study"]==r["study"] for x in bykind(db,k)),"请给每个阶段使用独立 study")
        d=ROOT/"studies"/ident(r["study"])
        p,r["binding"]=rh.frozen(d)
        need(not list((d/"runs").glob("*.json")) or r.get("retrospective") is True or replay,"已有结果须标 retrospective")

    elif k=="failure":
        ref(db,r["protocol"],"protocol")
        need(not any(x["protocol"]==r["protocol"] for x in bykind(db,"stage")),"阶段已封存，新增勘误请记 lesson 并重新评估")
    elif k=="evidence":
        need(r["origin"] in ("theory","external","experiment","other"),"证据来源")
    elif k=="stage":
        pr=ref(db,r["protocol"],"protocol")
        need(not any(x["protocol"]==pr["id"] for x in bykind(db,k)),"阶段已归档")
        need(r["outcome"] in ("pass","fail","uncertain"),"outcome")
        many(db,r["evidence"],"evidence")
        d=ROOT/"studies"/pr["study"]
        a=rh.audit(d)
        need(a["plan_sha256"]==pr["binding"],"计划指纹不符")
        failed=[x["id"] for x in bykind(db,"failure") if x["protocol"]==pr["id"]]
        need(sorted(r.get("failure_ids",[]))==sorted(failed),"失败清单不全")
        r["snapshot"]=dict(audit=a,runs={f.name:fingerprint(f) for f in sorted((d/"runs").glob("*.json"))})
        caution=("全文证据待补","并非所有配对达到实际意义阈值","盲集标识未核")
        hard=[v for v in a["flags"] if v not in caution and "预算耗尽" not in v]
        if r["outcome"]=="pass":
            need(a["pairs"] and all(r[i]=="checked" for i in ("leakage","fairness","evaluation")),"尚未核对有效性")
            if pr["stage"] in STAGES[3:]:
                need(not hard and not pr.get("retrospective") and r["training"]=="adequate","正式阶段受限")
                fields(r,"independent_set interval_method")
                need(all(type(r[j]) in (int,float) and math.isfinite(r[j]) for j in ("low","high")) and r["low"]<=r["high"],"区间")
                need(any(x["origin"]=="experiment" for x in many(db,r["evidence"],"evidence")),"缺实验材料")
        r["formal"]=pr["stage"] in STAGES[3:] and r["outcome"]=="pass"
    elif k=="claim":
        cat=r["category"]
        need(cat in ("fact","hypothesis","plan","speculation","observation","conclusion"),"主张类型")
        if cat in ("fact","observation","conclusion") or r.get("refs"):cite(db,r["refs"],cat in ("conclusion","fact"))
        if cat=="conclusion":
            approval(db,r,r["id"])
            fields(r,"counterevidence")
            for i in r["refs"]:
                if db[i]["kind"]=="stage":
                    independent(db,{"verification":r["verifications"][i]},db[i])
    elif k=="decision":
        need(r["authority"] in ("author","suggestion"),"authority")
        if r["authority"]=="author":fields(r,"receipt")
    elif k=="story":
        many(db,r["claims"],"claim")
        need(all(re.search("[一-龥]",r[j]) for j in ("question","gap","insight","mechanism","results")),"需中文大纲")
        need(isinstance(r["paragraphs"],list) and r["paragraphs"] and all(isinstance(x,str) and re.search("[一-龥]",x) for x in r["paragraphs"]),"中文段落目的")
    elif k=="revision":
        s=ref(db,r["story"],"story")
        approval(db,r,s["id"])
        need(s["claims"]==r["claims"] and r["consistency"]=="checked","主张发生漂移")
        draft=safe(ROOT,r["file"]).read_text(encoding="utf-8-sig")
        need(set(re.findall(r"\[\[([A-Za-z][\w-]*)\]\]",draft))==set(s["claims"]),"正文主张标记不符")
        need(r["coverage"]=="checked","缺反例和遗漏检查")
        fields(r,"paragraph_check technical_check")
    elif k in ("review","verification"):
        task=read(ROOT/"tasks"/(ident(r["task"])+".json"))
        role="reviewer" if k=="review" else "verifier"
        need(task["role"]==role and r["session"]!=task["parent"] and r.get("fresh") is True,"需要对应独立新会话")
        need(not any(x["session"]==r["session"] for t in ("review","verification") for x in bykind(db,t)),"独立会话重复")
        r["packet_sha"]=task["sha256"]

AUTO=("hash","utc","prev","artifact_sha","formal","snapshot","binding","packet_sha")
def history(deep=True):
    db={}; prev="0"
    for n,f in enumerate(sorted((ROOT/"records").glob("*.json")),1):
        rec=read(f)
        need(f.name==f"{n:06}.json" and rec["prev"]==prev,"记录顺序异常")
        if deep:
            r={i:v for i,v in rec.items() if i not in AUTO}
            check_record(db,r,True)
        else:
            r={i:v for i,v in rec.items() if i!="hash"}
        r.update(prev=prev,utc=rec["utc"])
        prev=sha(r)
        r["hash"]=prev
        need(r==rec,"记录、证据或实验已变 "+r["id"])
        db[r["id"]]=r
    return db,prev
def enter(f):
    db,prev=history()
    r=read(safe(ROOT/"inbox",f))
    check_record(db,r)
    r.update(prev=prev,utc=now())
    r["hash"]=sha(r)
    save(ROOT/"records"/f"{len(db)+1:06}.json",r)
    return {"saved":r["id"],"hash":r["hash"]}
def project_summary(db):
    hypotheses={x["topic"]:x["state"] for x in bykind(db,"hypothesis")}
    return dict(records=len(db),hypotheses=hypotheses,
        full=[x["id"] for x in bykind(db,"paper") if x["access"]=="full"],
        pending=[x["id"] for x in bykind(db,"paper") if x["access"]!="full"],
        failures=len(bykind(db,"failure")),claims={r["id"]:r["category"] for r in bykind(db,"claim")})
def subset(x,names):
    return {i:x[i] for i in names.split() if i in x}
def pack(a):
    db,_=history()
    role=a.role; spec=roleinfo(role)
    out=a.out.resolve()
    need(ROOT not in out.parents and not out.exists(),"包必须在工作区外全新目录")
    src=read(ROOT/"project.json")["source"]
    if src:need(Path(src).resolve() not in out.parents,"包不得写入源码目录")
    need(a.minutes>0 and a.tokens>0,"预算需为正数")
    ident(a.session)
    data=[]
    if role=="reviewer":
        need(len(a.ids)==1,"只给一个稿件版本")
        rev=ref(db,a.ids[0],"revision")
        text=safe(ROOT,rev["file"]).read_text(encoding="utf-8-sig")
        need("<!--" not in text and not re.search(r"(?i)([a-z]:\\|file://|@[\w.-]+\.\w+)",text),"清理批注、邮箱和本机路径")
        data=[{"manuscript":re.sub(r"\[\[[A-Za-z][\w-]*\]\]","",text)}]
    elif role in ("analyst","verifier"):
        need(len(a.ids)==1,"给出一个协议 ID")
        pr=ref(db,a.ids[0],"protocol")
        d=ROOT/"studies"/pr["study"]
        plan,h=rh.frozen(d)
        runs=rh.collect(d,plan,h)
        need(bool(runs),"空测量")
        data=[dict(design=subset(plan,"metric unit direction split_by steps training_scope seeds min_pairs min_groups meaningful_delta"),
             measurements=[dict(group="X" if arm=="baseline" else "Y",seed=seed,score=r["score"],converged=r["converged"]) for (arm,seed),r in runs.items()],
             failures=[dict(group={"baseline":"X","candidate":"Y"}.get(x["arm"],"other"),seed=x["seed"]) for x in bykind(db,"failure") if x["protocol"]==pr["id"]])]
    elif role=="orchestrator":
        need(not a.ids,"协调者只收状态")
        data=[project_summary(db)]
    elif role=="writer":
        need(len(a.ids)==2,"指定 story 和批准 ID")
        s=ref(db,a.ids[0],"story")
        approval(db,{"approval":a.ids[1]},s["id"])
        data=[subset(s,"question gap insight mechanism results paragraphs"),
            [subset(db[i],"id text scope category refs counterevidence") for i in s["claims"]],
            dict(failures=[subset(x,"reason lesson") for x in bykind(db,"failure")],
                 results=[dict(stage=db[x["protocol"]]["stage"],outcome=x["outcome"],uncertainty=x["uncertainty"],pairs=x["snapshot"]["audit"]["pairs"]) for x in bykind(db,"stage")])]
    else:
        allowed={"literature":"paper","ideation":"paper","designer":"hypothesis","engineer":"protocol"}
        for x in many(db,a.ids,allowed[role]):
            if role=="literature":data.append(subset(x,"title source question"))
            if role=="ideation":data.append(subset(x,"title access question mechanism conditions contribution limitation"))
            if role=="designer":data.append(subset(x,"statement scope prediction falsifier"))
            if role=="engineer":
                plan,_=rh.frozen(ROOT/"studies"/x["study"])
                data.append(subset(plan,"baseline candidate data_version preprocess evaluation metric unit seeds training_scope steps tuning_budget stop_rule gpu_minutes wall_minutes"))
    task="T"+uuid.uuid4().hex[:12]
    brief=dict(task=task,role=role,instruction=spec["developer_instructions"],
        effort=spec["model_reasoning_effort"],minutes=a.minutes,tokens=a.tokens,
        fresh_session=role in ("writer","reviewer","analyst","verifier"),
        permissions="仅阅读本包并回复。禁止访问历史、记忆、其他目录、网络或执行实验。超限停止，缺资料列缺口。")
    out.mkdir(parents=True)
    save(out/"task.json",brief)
    save(out/"input.json",data)
    receipt=dict(task=task,role=role,parent=a.session,inputs=a.ids,utc=now(),sha256=sha([brief,data]))
    save(ROOT/"tasks"/(task+".json"),receipt)
    return receipt
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="cmd",required=True)
    p=sub.add_parser("new")
    p.add_argument("destination",type=Path)
    p.add_argument("--source",type=Path)
    sub.add_parser("check")
    sub.add_parser("matrix")
    sub.add_parser("status")
    sub.add_parser("study").add_argument("name")
    sub.add_parser("record").add_argument("file")
    p=sub.add_parser("pack")
    p.add_argument("role",choices=ROLES)
    p.add_argument("out",type=Path)
    p.add_argument("ids",nargs="*")
    p.add_argument("--session",required=True)
    p.add_argument("--minutes",type=int,required=True)
    p.add_argument("--tokens",type=int,required=True)
    a=parser.parse_args()
    if a.cmd=="new":
        create(a.destination,a.source)
        return {"created":str(a.destination.resolve())}
    need(read(ROOT/"project.json")["schema"]==1,"项目版本")
    if a.cmd=="study":
        name=ident(a.name)
        rh.init(ROOT/"studies"/name)
        return {"study":name}
    if a.cmd=="record":return enter(a.file)
    if a.cmd=="pack":return pack(a)
    if a.cmd=="check":
        for k in ROLES:roleinfo(k)
    db,head=history(a.cmd=="check")
    if a.cmd=="matrix":
        return [subset(x,"id title access question source "+" ".join(EXTRA)) if x["access"]=="full" else subset(x,"id title access source question") for x in bykind(db,"paper")]
    return dict(**project_summary(db),head=head)
if __name__=="__main__":
    try:print(rh.encode(main()))
    except (ValueError,OSError,KeyError,TypeError,IndexError,AttributeError,OverflowError) as err:
        sys.exit("BLOCK "+str(err))
