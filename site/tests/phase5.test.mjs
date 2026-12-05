import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {DEFAULT_VIEW,priorityCandidates,validateView,upsertView,viewFile,parseViews,materialize,rank,csv} from '../dist/analysis.js';
const catalog=JSON.parse(fs.readFileSync(new URL('../dist/assets/catalog.json',import.meta.url)));
const bundle=JSON.parse(fs.readFileSync(new URL('../dist/assets/evidence-0-0.json',import.meta.url)));
const rows=materialize(bundle,20,.8,catalog.fingerprint);
const settings={...DEFAULT_VIEW};
test('selected priorities respond to each segment dimension; peer metrics remain intact',()=>{
 const selected=priorityCandidates(rows,settings);
 assert.equal(selected.length,1);assert.equal(selected[0].neighbourhood,'Hollywood');
 assert.equal(selected[0].room_type,'Entire home/apt');assert.equal(selected[0].bedroom_segment,'1 bedroom');
 assert.ok(Math.abs(selected[0].premium_pct_june-(-10.95427875567365))<1e-9);
 const other=priorityCandidates(rows,{...settings,neighborhood:'Manhattan Beach',bedroom:'3 bedroom'});
 assert.equal(other.length,1);assert.equal(rank(other)[0].direction,'Premium');
 assert.notEqual(selected[0].review_score,other[0].review_score);
 assert.equal(priorityCandidates(rows,{...settings,room:'not a room'}).length,0);
});
test('broader scopes are explicit and filter BEFORE ranking',()=>{
 const compare=priorityCandidates(rows,{...settings,scope:'comparable'});
 assert.ok(compare.length>1);assert.ok(compare.every(r=>r.room_type==='Entire home/apt'&&r.bedroom_segment==='1 bedroom'));
 assert.equal(priorityCandidates(rows,{...settings,scope:'market'}).length,2233);
 assert.equal(rank(rows).length,319);
 const fixture=[
  {neighbourhood:'A',room_type:'Private room',bedroom_segment:'1 bedroom',persistence_status:'Persistent premium',direction:'Premium',review_score:100},
  {neighbourhood:'Hollywood',room_type:'Entire home/apt',bedroom_segment:'1 bedroom',persistence_status:'Persistent discount',direction:'Discount',review_score:2},
  {neighbourhood:'B',room_type:'Entire home/apt',bedroom_segment:'1 bedroom',persistence_status:'Reversed',direction:'Unavailable',review_score:null}
 ];
 const result=rank(priorityCandidates(fixture,settings));assert.equal(result.length,1);assert.equal(result[0].rank,1);assert.equal(result[0].review_score,2);
 assert.equal(rank(priorityCandidates(fixture,settings),'Premium').length,0);
});
test('high threshold and absent evidence produce empty ranks, not invented zero gaps',()=>{
 const high=materialize(bundle,10000,.8);assert.equal(rank(high).length,0);
 assert.equal(rank(priorityCandidates(high,settings)).length,0);
 const absent=high.find(r=>r.listing_rows_march===null||r.listing_rows_june===null);
 assert.ok(absent);assert.equal(absent.persistence_status,'Insufficient evidence');assert.equal(absent.review_score,null);
});
test('portable views round-trip every setting and isolate immutable snapshots',()=>{
 const one=upsertView([],'A',settings,catalog);
 const changed={...settings,neighborhood:'Manhattan Beach',bedroom:'3 bedroom',snapshot:'march',stay:'1',source:'1',minimum:30,coverage:75,direction:'Premium',top:15,tab:'shortlist',scope:'comparable'};
 const two=upsertView(one,'B',changed,catalog);
 assert.deepEqual(parseViews(viewFile(two),catalog),two);
 changed.coverage=50;assert.equal(two[1].settings.coverage,75);assert.equal(two[0].settings.neighborhood,'Hollywood');
 const replaced=upsertView(two,'a',{...settings,minimum:25},catalog);
 assert.equal(replaced.length,2);assert.equal(replaced[0].settings.minimum,25);assert.equal(two[0].settings.minimum,20);
});
test('invalid imported settings are rejected atomically',()=>{
 for(const patch of [{minimum:0},{minimum:1.5},{minimum:true},{coverage:101},{coverage:'80'},{top:6},{neighborhood:'Unknown'},{bedroom:'Unknown'},{stay:'99'},{scope:'secret'},{tab:'bad'},{extra:1}]){
  assert.throws(()=>validateView({...settings,...patch},catalog));
 }
 assert.throws(()=>validateView({},catalog));assert.throws(()=>validateView(null,catalog));
 assert.throws(()=>parseViews('not json',catalog));assert.throws(()=>parseViews(' '.repeat(200001),catalog));
 assert.throws(()=>parseViews(JSON.stringify({format:'la-pricing-review-views',version:2,views:[]}),catalog));
 const good=upsertView([],'A',settings,catalog);
 assert.throws(()=>parseViews(viewFile([...good,...good]),catalog));
 assert.throws(()=>parseViews(viewFile([...good,{name:'Bad',settings:{...settings,room:'bad'}}]),catalog));
 assert.equal(good.length,1);
});
test('view names, limits, harmless markup and CSV contents remain safe',()=>{
 assert.throws(()=>upsertView([],' ',settings,catalog));assert.throws(()=>upsertView([],'x'.repeat(61),settings,catalog));
 assert.throws(()=>upsertView([],'bad\nname',settings,catalog));
 let views=[];for(let i=0;i<20;i++)views=upsertView(views,'View '+i,settings,catalog);
 assert.throws(()=>upsertView(views,'Overflow',settings,catalog));
 assert.equal(upsertView(views,'View 0',settings,catalog).length,20);
 const visible=rank(rows).slice(0,5);const exported=csv(visible);assert.equal(exported.split('\r\n').length,6);
 assert.ok(exported.includes('canonical_fingerprint'));assert.ok(exported.includes('warnings'));
});
