"""Integration test in a new directory. All evidence, identities and approvals are synthetic."""
import json,subprocess,sys,shutil
from pathlib import Path
base=Path(__file__).resolve().parent
tmp=Path(sys.argv[1]).resolve()
tmp.mkdir(parents=True)
repo=tmp/"示例源码"
repo.mkdir()
(repo/"AGENTS.md").write_text("CANARY",encoding="utf8")
d=tmp/"示例研究"
def cli(*args,block="",root=d):
    x=subprocess.run([sys.executable,"-I","-X","utf8",root/"lab.py",*args],capture_output=True,encoding="utf8")
    if block:
        assert x.returncode and block in x.stderr,(args,x.stderr,x.stdout)
        print("PASS rejected",block)
        return
    assert x.returncode==0,(args,x.stderr)
    return json.loads(x.stdout)
cli("new",d,"--source",repo,root=base)
cli("new",d,root=base,block="全新目录")
cli("new",repo/"nested","--source",repo,root=base,block="源码目录之外")
assert cli("check")["records"]==0
sys.path.insert(0,str(d/"tools"))
sys.dont_write_bytecode=True
import rh
def write(f,x):
    f.write_text(rh.encode(x),encoding="utf8")
def rec(kind,id,block="",**kw):
    write(d/"inbox"/"test.json",dict(kind=kind,id=id,**kw))
    return cli("record","test.json",block=block)
def pack(role,*ids,block=""):
    return cli("pack",role,tmp/role,*ids,"--session","Parent","--minutes","4","--tokens","800",block=block)
rec("paper","P0",title="Demo",source="toy",question="Q",access="abstract")
rec("claim","C0","摘要不可作证",text="unsupported",scope="toy",refs=["P0"],category="fact")
rec("paper","P1",**{k:"synthetic" for k in "title source question method formula figures experiment conclusion mechanism conditions contribution baseline limitation reuse".split()},access="full")
assert len(cli("matrix"))==2
def hyp(id,state,block="",**kw):
    rec("hypothesis",id,block,topic="T",state=state,statement="synthetic",scope="toy",**kw)
hyp("H0","PROPOSED")
hyp("Hbad","CONTRADICTED","非法假设迁移")
hyp("H1","TESTABLE",prediction="PRIVATE",falsifier="toy")
hyp("H2","PILOT")
p=dict(question="PRIVATE",mechanism="toy",nearest="A",difference="toy",falsifier="toy",baseline="A",candidate="B",
       metric="loss",direction="min",meaningful_delta=.1,unit="m",split_by="flight",train=["T"],dev=["D1","D2"],sealed_ids=["SENSITIVE"],
       data_version="v1",preprocess="toy",evaluation="v1",tuning_budget="0",seeds=[1,2],min_pairs=2,min_groups=2,precision_reason="fixture only",
       training_scope="full",steps=10,stop_rule="toy",gpu_minutes=5,token_limit=5000,wall_minutes=10)
for i,stage in enumerate(["correctness","learnability","pilot","formal","generalization"]):
    name="S"+str(i)
    cli("study",name)
    folder=d/"studies"/name
    write(folder/"plan.json",p)
    write(folder/"usage.json",dict(tokens=30,wall_minutes=1,other_gpu_minutes=0,verified=True))
    h=rh.digest((folder/"plan.json").read_bytes())
    write(folder/"lock.json",dict(sha256=h,utc="synthetic"))
    info=dict(hyp="H2",study=name,effect="PRIVATE",controls="A",independence="toy",uncertainty="toy",selection="toy",failure_rule="keep")
    if i==0:rec("protocol","Bad","前级未通过",stage="formal",**info)
    pr="Protocol"+str(i)
    rec("protocol",pr,stage=stage,**info)
    for arm in ["baseline","candidate"]:
        for seed in p["seeds"]:
            log=arm+str(seed)+".log"
            r={k:p[k] for k in "dev data_version preprocess evaluation tuning_budget training_scope steps".split()}
            r.update(arm=arm,seed=seed,score=seed-(arm=="candidate")*.1,converged=True,plan_sha256=h,code="toy",config=arm,command="fixture",environment="synthetic",hardware="CPU",checkpoint="toy",gpu_minutes=0,log=log)
            write(folder/log,r)
            write(folder/"runs"/(arm+str(seed)+".json"),dict(run=r,log_sha256=rh.validate(folder,p,h,r),run_sha256=rh.digest(rh.encode(r).encode())))
    ev="E"+str(i)
    f="evidence/"+ev+".json"
    write(d/f,rh.audit(folder))
    rec("evidence",ev,origin="experiment",scope="toy",locator="pairs",file=f)
    keys=dict(protocol=pr,outcome="pass",evidence=[ev],uncertainty="synthetic",leakage="checked",fairness="checked",
              training="adequate",evaluation="checked",failures="toy",independent_set="toy",interval_method="toy",low=0,high=1)
    if i==0:
        write(d/"evidence"/"failure.txt","synthetic failed trial")
        rec("failure","F1",protocol=pr,arm="baseline",seed="1",reason="toy",cost="0",lesson="toy",file="evidence/failure.txt")
        rec("stage","Rbad","失败清单不全",**keys)
        keys["failure_ids"]=["F1"]
    rec("stage","R"+str(i),**keys)
    if i==2:
        hyp("Hbad","SUPPORTED","缺本轮正式证据",result="R2")
        rec("claim","Over","仅限条件观察",category="conclusion",text="toy",scope="toy",refs=["R2"])
print("PASS five stages with synthetic runs")
pack("orchestrator")
pack("literature","P0")
pack("ideation","P1")
pack("designer","H1")
pack("engineer","Protocol3")
pack("analyst","Protocol3")
v=pack("verifier","Protocol3")
write(d/"reviews"/"v.txt","synthetic")
rec("verification","V",task=v["task"],session="Separate",fresh=True,findings="synthetic",file="reviews/v.txt")
def approve(subject):
    rec("decision","A"+subject,subject=subject,authority="author",receipt="synthetic fixture only",choice="approve",rationale="test")
approve("H3")
hyp("H3","SUPPORTED",result="R3",approval="AH3",verification="V",reason="toy")
approve("C")
rec("claim","C",text="toy",scope="toy",category="conclusion",refs=["R3"],verifications={"R3":"V"},approval="AC",counterevidence="toy")
rec("story","Story",question="问题",gap="差距",insight="洞察",mechanism="机制",results="合成",paragraphs=["目的"],claims=["C"])
pack("writer","Story","AC",block="缺作者确认")
approve("Story")
pack("writer","Story","AStory")
draft=d/"manuscripts"/"v.md"
draft.write_text("synthetic [[C]]",encoding="utf8")
args=dict(story="Story",approval="AStory",file="manuscripts/v.md",coverage="checked",consistency="checked",changes="toy",paragraph_check="toy",technical_check="toy")
rec("revision","Rev","漂移",claims=["D"],**args)
rec("revision","Rev",claims=["C"],**args)
rv=pack("reviewer","Rev")
assert rh.read(tmp/"reviewer"/"input.json")==[{"manuscript":"synthetic "}]
for role in ["analyst","verifier","reviewer"]:
    raw=(tmp/role/"input.json").read_text(encoding="utf8")
    assert not any(t in raw for t in ["PRIVATE","SENSITIVE","CANARY"])
write(d/"reviews"/"r.txt","toy")
args=dict(task=rv["task"],fresh=True,findings="toy",severity="minor",file="reviews/r.txt")
rec("review","Review","独立新会话",session="Parent",**args)
rec("review","Review",session="ReviewSession",**args)
print("PASS 9 role packets, marker isolation, simulated approvals and independent receipts")
assert cli("check")["hypotheses"]=={"T":"SUPPORTED"}
draft.write_text("tampered [[C]]",encoding="utf8")
cli("check",block="已变")
clean=tmp/"clean"
cli("new",clean)
assert cli("check",root=clean)["records"]==0 and not list((clean/"tasks").iterdir())
assert [x.name for x in repo.iterdir()]==["AGENTS.md"] and (repo/"AGENTS.md").read_text()=="CANARY"
print("PASS clean transfer and unchanged source project")
