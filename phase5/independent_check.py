"""Independent raw-data audit; stdlib only, no project calculation imports."""
import csv, gzip, json, re, math, statistics, hashlib, argparse
from pathlib import Path
from collections import defaultdict
from datetime import datetime, timezone

def run(root):
    bundle_path=root/'site/dist/assets/evidence-0-0.json'
    bundle=json.loads(bundle_path.read_text(encoding='utf-8'))
    prepared=[dict(zip(bundle['columns'],v)) for v in bundle['rows']]
    price_re=re.compile(r'^[+-]?\$?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{1,2})?$')
    number_re=re.compile(r'^[+-]?\d+(?:\.\d+)?$')
    rooms={'entire home/apt':'Entire home/apt','private room':'Private room','shared room':'Shared room','hotel room':'Hotel room'}
    norm=lambda s:' '.join(s.split()) or 'Unknown'
    groups={};peers={};inputs=[]
    for date,period in [('2026-03-16','march'),('2026-06-15','june')]:
        path=root/'data/raw'/('listings-'+date+'.csv.gz')
        groups[period]=defaultdict(lambda:[0,[]]);peers[period]=defaultdict(lambda:[0,[]])
        seen=set();raw_count=0;valid_dimensions=0
        with gzip.open(path,'rt',encoding='utf-8',newline='') as handle:
            for row in csv.DictReader(handle):
                raw_count+=1;lid=row['id'].strip()
                if not lid or lid in seen:raise AssertionError('Bad compound key '+date)
                seen.add(lid)
                hood=norm(row['neighbourhood_cleansed']);room=rooms.get(norm(row['room_type']).casefold(),'Unknown')
                raw_bed=row['bedrooms'].strip()
                if hood=='Unknown' or room=='Unknown' or not number_re.fullmatch(raw_bed):continue
                bed=float(raw_bed)
                if not math.isfinite(bed) or bed<0 or not bed.is_integer():continue
                bedroom='Studio' if bed==0 else str(int(bed))+' bedroom' if bed<6 else '6+ bedrooms'
                key=(hood,room,bedroom);pkey=(room,bedroom);valid_dimensions+=1
                groups[period][key][0]+=1;peers[period][pkey][0]+=1
                token=row['price'].strip()
                if price_re.fullmatch(token):
                    value=float(token.replace('$','').replace(',',''))
                    if math.isfinite(value) and value>0:
                        groups[period][key][1].append(value);peers[period][pkey][1].append(value)
        inputs.append({'snapshot':date,'path':path.relative_to(root).as_posix(),'raw_rows':raw_count,'valid_dimension_rows':valid_dimensions,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    def summary(item):
        if item is None:return dict.fromkeys(['listing_rows','priced_rows','price_coverage','median_price_usd','p25_price_usd','p75_price_usd'])
        count,prices=item;values=sorted(prices)
        def q(p):
            if not values:return None
            position=(len(values)-1)*p;i=int(position);fraction=position-i
            return values[i]+fraction*(values[min(i+1,len(values)-1)]-values[i])
        return {'listing_rows':count,'priced_rows':len(values),'price_coverage':len(values)/count,'median_price_usd':statistics.median(values) if values else None,'p25_price_usd':q(.25),'p75_price_usd':q(.75)}
    errors=[];checks=0
    def check(actual,expected,label):
        nonlocal checks
        checks+=1
        same=actual is None if expected is None else actual is not None and math.isclose(float(actual),float(expected),rel_tol=1e-10,abs_tol=1e-9)
        if not same:errors.append({'field':label,'prepared':actual,'independent':expected})
    samples=[]
    targets={('Hollywood','Entire home/apt','1 bedroom'),('Hollywood','Entire home/apt','3 bedroom'),('Manhattan Beach','Entire home/apt','3 bedroom')}
    for r in prepared:
        key=(r['neighbourhood'],r['room_type'],r['bedroom_segment']);effective=[]
        sample={'segment':list(key),'snapshots':{}}
        for period in ['march','june']:
            local=summary(groups[period].get(key))
            peer=summary(peers[period].get(key[1:])) if key in groups[period] else summary(None)
            for prefix,stats in [('',local),('peer_',peer)]:
                for field,value in stats.items():check(r[prefix+field+'_'+period],value,'|'.join(key)+'|'+prefix+field+'_'+period)
            median=local['median_price_usd'];pm=peer['median_price_usd']
            sufficient=local['priced_rows'] is not None and local['priced_rows']>=20 and peer['priced_rows']>=20 and pm is not None and pm>0
            premium=100*(median/pm-1) if sufficient else None;effective.append(premium)
            if key in targets:
                sample['snapshots'][period]={'local':local,'inclusive_LA_peer':peer,'default_minimum':20,'default_sufficient':sufficient,'premium_pct':premium}
                if sufficient:check(r['premium_pct_'+period],premium,'sample default premium '+str(key)+' '+period)
        if key in targets:
            m,j=effective
            status='Insufficient evidence' if m is None or j is None else 'Persistent premium' if m>0 and j>0 else 'Persistent discount' if m<0 and j<0 else 'Reversed' if m*j<0 else 'Neutral'
            score=min(abs(m),abs(j)) if status in ['Persistent premium','Persistent discount'] else None
            sample['default_persistence_status']=status;sample['default_review_score']=score
            if m is not None and j is not None:
                checks+=1
                if r['persistence_status']!=status:errors.append({'field':'persistence '+str(key),'prepared':r['persistence_status'],'independent':status})
                check(r['review_score'],score,'sample review score '+str(key))
            samples.append(sample)
    return {'status':'passed' if not errors else 'failed','generated_at_utc':datetime.now(timezone.utc).isoformat(),'scope':'Original gzip CSVs independently parsed with Python stdlib; all stay/source categories (evidence-0-0.json); all prepared segments local and inclusive LA peer counts, coverage, median and linear quartiles; three sample default minimum/persistence/score checks','limitations':['Does not cover the other eleven stay/source filter bundles.','Default minimum-20 premium, persistence and score checks cover three named examples, not all segments.','Local numerical audit only; no browser or live deployment claim.'],'method':{'project_calculation_functions_imported':False,'dimension_rules':'Whitespace normalization; known neighborhood/canonical room; nonnegative integral bedrooms:0=Studio,1-5 explicit,6+=6+ bedrooms','price_rules':'Ordinary optional USD/comma tokens; finite positive only; missing prices remain in listing denominator','peer_definition':'Pool all known LA neighborhoods including selected; same room/bedroom','median':'statistics.median','quartiles':'Sorted values at (n-1)*q, linearly interpolated','premium':'100*(local median / inclusive LA peer median - 1); both priced counts>=20','persistence':'Same nonzero sign across both dates','score':'Smaller absolute March/June premium, percentage points','relative_tolerance':1e-10,'absolute_tolerance':1e-9},'inputs':inputs,'prepared_bundle':{'path':bundle_path.relative_to(root).as_posix(),'sha256':hashlib.sha256(bundle_path.read_bytes()).hexdigest()},'prepared_segments':len(prepared),'numeric_and_status_checks':checks,'mismatch_count':len(errors),'mismatches':errors,'samples':samples}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output',type=Path)
    args=parser.parse_args();root=args.root.resolve()
    output=args.output or root/'phase5/reports/independent_check.json'
    report=run(root);output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:report[k] for k in ['status','prepared_segments','numeric_and_status_checks','mismatch_count']},indent=2))
    print('Report: '+str(output.resolve()))
    raise SystemExit(0 if report['status']=='passed' else 1)

if __name__=='__main__':main()
