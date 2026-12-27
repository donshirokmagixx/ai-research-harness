"""Offline integration checks. Only creates synthetic data under the supplied new directory."""
import sys,json,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent
skill=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else root/"ai-research-harness"
out=Path(sys.argv[1]).resolve()
out.mkdir(parents=True)
d=out/"synthetic"
def run(op,*args,block=None):
    p=subprocess.run([sys.executable,"-I","-X","utf8",skill/"scripts/rh.py",op,d,*args],capture_output=True,encoding="utf8")
    if block is not None:
        assert p.returncode and block in p.stderr,p
        print("PASS rejected",block)
    else:
        assert p.returncode==0,p.stderr
        return p.stdout.strip()
def put(name,o):
    (d/name).write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding="utf8")
run("init")
p=dict(question="合成测试，B 是否减小误差",mechanism="synthetic",nearest="A",difference="滤波",falsifier="误差不降",
       baseline="A",candidate="B",metric="error",direction="min",meaningful_delta=0.1,unit="m",split_by="flight",
       train=["T1"],dev=["D1","D2"],sealed_ids=["H1"],data_version="toy",preprocess="same",evaluation="v1",
       tuning_budget="0 trials",seeds=[1,2,3],min_pairs=3,min_groups=2,precision_reason="fixture only",
       training_scope="full",steps=10,stop_rule="10 steps",gpu_minutes=5,token_limit=500,wall_minutes=10)
put("plan.json",dict(p,dev=["t1"]))
run("lock",block="泄漏")
put("plan.json",p)
h=run("lock")
put("plan.json",dict(p,steps=5))
run("audit",block="计划改变")
put("plan.json",p)
cards=json.loads((skill/"references/rl-card.json").read_bytes())
put("papers.json",cards+[dict(id="P2",title="toy",source="fixture",access="abstract")])
assert json.loads(run("papers"))["pending"]==["P2"]
print("PASS abstract held")
put("papers.json",cards)
assert "缺配对" in run("audit") and "成本待核" in run("audit")
put("usage.json",dict(tokens=20,wall_minutes=1,verified=True,other_gpu_minutes=0))
for arm in ["baseline","candidate"]:
    for seed in p["seeds"]:
        name=arm+str(seed)+".log"
        score=seed+1-(arm=="candidate")*.25
        put(name,dict(seed=seed,arm=arm,score=score))
        r={k:p[k] for k in "dev data_version preprocess evaluation tuning_budget training_scope steps".split()}
        r.update(arm=arm,seed=seed,score=score,converged=True,plan_sha256=h,code="toy-v1",config=arm,command="verify.py",environment="synthetic",hardware="CPU",checkpoint="toy",gpu_minutes=0,log=name)
        if arm=="baseline" and seed==1:
            for k,v in [("steps",1),("training_scope","frozen"),("tuning_budget","100")]:
                put("temp.json",dict(r,**{k:v}))
                run("add",d/"temp.json",block="不可比 "+k)
        put("temp.json",r)
        run("add",d/"temp.json")
result=json.loads(run("audit"))
assert result["median_gain"]==.25 and not result["flags"]
print("PASS 3 synthetic pairs, gain 0.25")
put("usage.json",dict(tokens=500,wall_minutes=1,verified=True,other_gpu_minutes=0))
assert "预算耗尽" in run("audit")
(d/"draft.md").write_text("匿名合成稿",encoding="utf8")
(d/"steering.md").write_text("SECRET",encoding="utf8")
for role in ["reader","runner","writer","reviewer"]:
    run("pack",role,out/role)
    raw=(out/role/"input.json").read_text(encoding="utf8")
    assert "SECRET" not in raw and "H1" not in raw
    if role=="reviewer": assert json.loads(raw)==dict(manuscript="匿名合成稿")
print("PASS budget, 4 packet allowlists and reviewer manuscript only")
put(name,{"score":99})
run("audit",block="日志改变")
put(name,dict(seed=seed,arm=arm,score=score))
print("PASS restored log, budget intentionally exhausted")
print(run("audit"))
