"""Produce a complete local job directly from an approved external AI package."""
import argparse
import json
from pathlib import Path
import tempfile
import subprocess

import director as d


def unique_object(pairs):
    result={}
    for key,value in pairs:
        d.require(key not in result,f'Duplicate JSON key: {key}')
        result[key]=value
    return result


def reject_constant(value):
    raise ValueError(f'Invalid JSON constant: {value}')


def check_package(package):
    d.require_known_fields(package,'package',{'plan','publishing','notes'})
    plan,publishing=package['plan'],package['publishing']
    d.require(isinstance(plan,dict) and type(plan.get('version')) is int and plan['version']==2,'Package requires a V2 plan')
    d.require_known_fields(publishing,'publishing',{'title','caption','cover','hashtags','pinned_comment'})
    for key in ('title','caption'):
        d.require(isinstance(publishing.get(key),str) and publishing[key].strip(),f'Publishing {key} required')
    for key in ('cover','pinned_comment'):
        if key in publishing:
            d.require(isinstance(publishing[key],str),f'Publishing {key} must be text')
    tags=publishing.get('hashtags',[])
    d.require(isinstance(tags,list) and all(isinstance(t,str) and t.strip() for t in tags),'Hashtags must be a list of strings')
    notes=package.get('notes',[])
    d.require(isinstance(notes,list) and all(isinstance(n,str) for n in notes),'Notes must be a list of strings')
    approved={'beats':d.v2.plan_copy(plan)}
    return plan,publishing,approved


def produce(source, output):
    d.require(not output.exists(),'Use a new job directory')
    raw=source.read_bytes()
    package=json.loads(raw.decode('utf-8-sig'),object_pairs_hook=unique_object,parse_constant=reject_constant)
    plan,publishing,approved=check_package(package)
    # Build before creating a deliverable directory. A rejected plan leaves
    # no misleading partial job; never overwrite an existing directory.
    with tempfile.TemporaryDirectory() as td:
        work=Path(td)
        report=d.build(plan,work/'video.mvm',approved)
        report['output']=str(output/'video.mvm')
        def dump(name,data):
            (work/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        (work/'package.json').write_bytes(raw)
        dump('approved.json',approved)
        dump('plan.json',plan)
        dump('qa.json',report)
        script=['# '+publishing['title'],'']
        for i,(copy,beat) in enumerate(zip(approved['beats'],report['beats']),1):
            script.extend([f'## Beat {i} · {beat["seconds"]:.2f}s',copy,''])
        (work/'script.md').write_text('\n'.join(script),encoding='utf-8')
        parts=['# '+publishing['title'],publishing['caption']]
        for key in ('cover','pinned_comment'):
            if publishing.get(key):
                parts.extend(['## '+key.replace('_',' ').title(),publishing[key]])
        if publishing.get('hashtags'):
            parts.append(' '.join(publishing['hashtags']))
        (work/'publishing.md').write_text('\n\n'.join(parts)+'\n',encoding='utf-8')
        output.mkdir(parents=True,exist_ok=False)
        for path in work.iterdir():
            with (output/path.name).open('xb') as f:
                f.write(path.read_bytes())
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('package',type=Path)
    p.add_argument('new_job_dir',type=Path)
    a=p.parse_args()
    try:
        print(json.dumps(produce(a.package,a.new_job_dir),indent=2))
    except (ValueError,KeyError,TypeError,OSError,subprocess.TimeoutExpired) as exc:
        p.exit(1,f'Error: {exc}\n')


if __name__=='__main__':
    main()
