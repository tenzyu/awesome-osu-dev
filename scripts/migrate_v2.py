#!/usr/bin/env python3
"""One-time historical migration; never run on a populated registry."""
from registry import *
import csv

def obj(props,required=None):return {'type':'object','properties':props,'required':list(props) if required is None else required,'additionalProperties':False}
def array(items):return {'type':'array','items':items,'uniqueItems':True}
def enum(*v):return {'enum':list(v)}
S={'type':'string','minLength':1};N={'type':['string','null']};I={'type':'string','pattern':ID.pattern};A=array(S);refs=array(I)
# Keep a strict schema for the generated historical projection; derive unchanged field constraints.
def schemas(root):
    old=read(root/'schemas/legacy-projection.json');p=copy.deepcopy(old['properties'])
    ep=p.pop('evidence')['items'];ep['properties']['id']=I;ep['required'].append('id');write(root/'schemas/evidence.json',ep)
    for k in ('repository','repository_metadata','clients'):p.pop(k)
    version=obj({'kind':enum('exact','range','unspecified'),'value':N,'scheme':N})
    scope=obj({'target':enum('lazer','stable','tourney','format','api','other','client-independent','alternative'),'facet':enum(*sorted(FACETS)), 'subject_version':version,'target_version':version,'rulesets':A,'platforms':A,'constraints':A})
    ass=obj({'id':I,'capability':S,'scope':scope,'outcome':enum(*sorted(OUTCOMES)),'verification':enum(*LEVEL),'evidence_ids':refs,'last_verified':N,'disposition':enum('current','stale','conflicting','superseded'),'limitations':A})
    p.update({'repository_id':{'type':['string','null']},'legacy_clients':old['properties']['clients'],'evidence_ids':refs,'relevance':enum('accepted','unresolved','rejected'),'assertions':array(ass)})
    write(root/'schemas/resource.json',obj(p))
    observation=obj({'value':{},'observed_at':S,'receipt':I})
    repo=obj({'id':I,'provider':enum('github'),'host':enum('github.com'),'provider_id':{'type':['string','null'],'pattern':'^[0-9]+$'},'path':S,'aliases':A,'resolution':enum('provisional','resolved','conflict','tombstoned'),'fork_of':N,'observations':{'type':'object','properties':{k:observation for k in FIELDS},'additionalProperties':False},'attempts':{'type':'object','additionalProperties':obj({'state':enum('ok','not-modified','not-found-or-hidden','rate-limited','access-denied','transient-failure','conflict','not-applicable'),'at':S,'source':S,'etag':N,'detail':N,'fields':A})}})
    write(root/'schemas/repository.json',repo)

VOC={
'replay.decode':('Decode replay files','リプレイを解析・読み込む',['osr','replay parser','リプレイ パーサ','リプレイ 読み込み','リプレイ解析']),
'replay.encode':('Encode replay files','リプレイを書き出す',['replay writer','replay serialization','リプレイ 書き出し']),
'replay.evaluate':('Evaluate gameplay judgements','判定を再計算',['headless judgement','reference engine','re-simulate','判定','ヘッドレス','参照実装']),
'beatmap.decode':('Decode beatmap data','譜面を読み込む',['osu parser','beatmap parser','譜面 パーサ','譜面 読み込み']),
'beatmap.encode':('Encode beatmap data','譜面を書き出す',['beatmap serializer','譜面 書き出し']),
'embedding.object':('Contextual object tokens','オブジェクト単位埋め込み',['token-level','contextual tokens','ヒットオブジェクト','トークン 埋め込み']),
'embedding.segment':('Local segment representation','区間埋め込み',['local embedding','16 seconds','16秒','区間 埋め込み','譜面埋め込み']),
'embedding.map':('Whole-map embedding','譜面全体埋め込み',['whole map embedding','map representation','譜面全体']),
'pattern.retrieve':('Pattern retrieval','パターン検索',['pattern search','similar maps','類似譜面','パターン検索']),
'pattern.constrained-retrieve':('Constrained similarity retrieval','制約付き類似検索',['diverge','steer','contrastive retrieval','他の技能を固定','一つのスキル','制約付き','異なるスキル']),
 'timing.estimate':('Estimate timing from audio','音源からタイミング推定',['red lines','bpm estimation','音源','タイミングポイント','変拍子','テンポ']),
'mapping.validate':('Validate beatmaps','譜面を検証',['mapset verifier','custom check','譜面検証','ランク条件']),
'mapping.revision-compare':('Compare beatmap revisions','譜面差分比較',['revision compare','strain timeline','譜面差分']),
'storage.realm.read':('Read lazer Realm storage','Realmを読み込む',['realm','client.realm','データベース 読み込み']),
'storage.export':('Export library data','曲庫をエクスポート',['export library','lazer2stable','移行','曲庫']),
'storage.deduplicate':('Deduplicate storage','ファイル重複削減',['hardlink','hard link','重複削減','重複排除']),
'storage.collection':('Manage collections','コレクション管理',['collection manager','collection export','コレクション']),
'skin.mix':('Mix skin elements','スキン合成',['skin mixer','skin mix','スキン 混合','スキン 合成']),
' audio.hitsound':('Edit or copy hitsounds','ヒットサウンド編集',['hitsound','ヒットサウンド','ヒット音']),
'practice.attempt-log':('Recover incomplete attempts','未完了プレイ記録',['unfinished attempts','session log','未完了','リトライ記録']),
 'rating.reproduce':('Reproduce historical rating','過去の大会Rating再現',['tournament historical rating','database replica','大会当時','レーティングを','スナップショットから再現']),
 'rating.calculate':('Calculate ratings','レーティング計算',['plackett luce','rating engine']),
 'difficulty.calculate':('Compute difficulty or performance','難易度・PP算出',['pp calculator','strain','難易度計算','PP計算']),
 'replay.render':('Render replay','リプレイ描画',['replay video','replay renderer','リプレイ 動画']),
 'telemetry.read':('Read broadcast telemetry','配信テレメトリ',['overlay','streaming telemetry','配信','テレメトリ']),
 'api.client':('Use public API','APIクライアント',['api wrapper','oauth','API ラッパー']),
 'input.driver':('Tablet input driver','タブレットドライバ',['tablet driver','hid','タブレット']),
 'generation.beatmap':('Generate beatmaps','譜面生成',['beatmap generator','automatic mapping','譜面生成','自動作譜']),
 'client.launch':('Launch or update clients','クライアント起動・更新',['launcher','updater','ランチャー']),
 'network.lobby':('Manage multiplayer rooms','マルチ部屋管理',['lobby','host rotation','マルチ']),
 'mapping.convert':('Convert charts','譜面変換',['chart conversion','譜面 変換'])}
VOC={k.strip():{'label_en':v[0],'label_ja':v[1],'synonyms':v[2]} for k,v in VOC.items()}


def primary_entry(d,kind='project',category='storage',rulesets=None,clients=None,tags=None,status='unknown',name=None):
    repo=d['repository'];rid='gh-resource-'+hashlib.sha256(repo.lower().encode()).hexdigest()[:16];desc=d.get('description',d.get('feature'))
    return {'id':rid,'name':name or repo.split('/')[-1],'url':'https://github.com/'+repo,'repository':repo,'category':category,'kind':kind,'description':desc,'tags':tags or [],'rulesets':rulesets or ['unknown'],'clients':clients or ['unknown'],'license':{'code':d.get('license') or 'unknown','weights':'not-applicable','data':'not-applicable','resources':'unknown'},'status':status,'verification':'documented','last_verified':'2026-12-13','last_checked':'2026-12-13','curated':False,'aliases':[],'parent':None,'relations':[],'limitations':d.get('limitations','Documented features only; version and runtime behavior not independently tested.'),'origins':['round:release-initial'],'evidence':[{'url':d['url'],'claim':desc,'level':'documented','blob_sha':d.get('blob_sha',d.get('readme_blob')),'locator':'README.md','checked_at':'2026-12-13','source_type':'primary-document','access':'retrieved'}],'repository_metadata':None}

def assertion(reg,rid,cap,facet='other',target='other',version=None,subject=None,outcome='supported',level='documented',constraints=None,platforms=None,source=None,rulesets=None):
    r=reg.resources[rid]
    es=[ev for ev in reg.resource_evidence(r) if ev['access']=='retrieved' and LEVEL[ev['level']]>=LEVEL[level] and ev['source_type'] not in {'directory','repository-metadata','inherited-ledger'}]
    if source:es=[ev for ev in es if source in ev['url']]
    if not es:raise ValueError('no relevant evidence '+rid)
    # scope is conservative; no compatibility inferred from legacy label alone.
    v=lambda x:{'kind':'exact' if x else 'unspecified','value':x,'scheme':'literal' if x else None}
    a={'capability':cap,'scope':{'target':target,'facet':facet,'subject_version':v(subject),'target_version':v(version),'rulesets':rulesets or r['rulesets'],'platforms':platforms or ['unknown'],'constraints':constraints or []},'outcome':outcome,'verification':level,'evidence_ids':[es[0]['id']],'last_verified':es[0]['checked_at'],'disposition':'current','limitations':[r['limitations']] if r['limitations'] else []}
    a={'id':'as-'+digest([rid,a])[:24],**a};r['assertions'].append(a);reg.save('resources',r)

def main():
    root=ROOT
    if list((root/'registry/resources').glob('*.json')):raise SystemExit('refusing to overwrite populated registry')
    schemas(root);write(root/'registry/capabilities.json',VOC)
    reg=Registry(root);old=read(root/'experiments/registry-v3/fixtures/catalog-index.json')
    for e in old['records']:add_resource(reg,e)
    tail=read(root/'experiments/registry-v3/long_tail.json');new={}
    configs=[('storage',['stable','lazer'],['rust','deduplication','hardlink']),('rendering',['stable','lazer'],['rust','skin','export']),('storage',['stable','lazer'],['rust','storage','export']),('storage',['lazer'],['rust','collection','import']),('storage',['stable','lazer'],['rust','library','realm']),('storage',['lazer'],['rust','collection','realm']),('audio',['agnostic'],['rust','hitsound']),('audio',['agnostic'],['rust','hitsound'])]
    for d,(cat,clients,tags) in zip(tail,configs):
        r=add_resource(reg,primary_entry(d,category=cat,clients=clients,tags=tags),d['provider_id']);new[d['repository']]=r['id']
        repo=reg.repos[r['repository_id']];eid=reg.add_evidence({'url':'https://api.github.com/repos/'+repo['path'],'claim':'Historical design metadata receipt: '+json.dumps({k:d[k] for k in ['provider_id','stars','pushed_at','license','fork']},sort_keys=True),'level':'documented','blob_sha':None,'locator':'experiments/registry-v3/long_tail.json','checked_at':'2026-12-13','source_type':'repository-metadata','access':'retrieved'})
        for field,val in [('stars',d['stars']),('pushed_at',d['pushed_at']),('detected_license',d['license']),('language','Rust')]:
            if val is not None:repo['observations'][field]=observed(val,'2026-12-13',eid)
        reg.save('repositories',repo)
    with (root/'discovery/receipts/initial-primary.tsv').open() as f:
        for d in csv.DictReader(f,delimiter='|'):
            r=add_resource(reg,primary_entry(d,d['kind'],d['category'],d['rulesets'].split(','),d['clients'].split(','),d['tags'].split(','),d['status'],d['name']),d['provider_id']);new[d['repository']]=r['id']
    # Explicit, scoped assertions for the independently inspected sources. Unknown remains unknown elsewhere.
    def ass(rid,c,facet='other',target='other',**kw):assertion(reg,new.get(rid,rid),c,facet,target,**kw)
    for c,f in [('replay.decode','file-read'),('replay.encode','file-write')]:
        for t in ('stable','lazer'):ass('osr-rs',c,f,t,source='README.md')
    ass('lars-osu-replay-parser','replay.decode','file-read','format',level='source-verified',source='src/lib.rs')
    for rid in ('sailor-osr-parser','nerdfleury-osu-parser','osrparse','osuparsers-cs','osu-parsers-ts','osu-analysis','replayanalyzer-cmyui','replayviewer-js'):
        ass(rid,'replay.decode','file-read','format')
    for rid in ('rosu-map','osu-beatmap-parser','osuparse','osu-parsers-ts','osuparsers-cs'):
        ass(rid,'beatmap.decode','file-read','format')
    ass('rosu-map','beatmap.encode','file-write','format');ass('rosu-map','beatmap.decode','upstream-derived','lazer',version='8bd65d9938a10fc42e6409501b0282f0fa4a25ef',constraints=['Pinned source port; not runtime parity'])
    ass('lazer-oracle','replay.evaluate','semantic-reference','lazer',version='2026.1203.0',constraints=['Headless clock and failure policy modified','Standard scope'])
    ass('tapweave-reference','replay.evaluate','semantic-reference','lazer',version='2026.804.2',constraints=['Unmodded reference sessions, pinned source','Not all-version parity'],outcome='partial')
    ass('bobert-tokens','embedding.object','client-independent','client-independent',level='source-verified');ass('bobert','embedding.map','client-independent','client-independent')
    ass('cm3p-local','embedding.segment','client-independent','client-independent',constraints=['Documented approximate 16-second output shape; alignment not tested']);ass('cm3p','embedding.map','client-independent','client-independent')
    ass('mapmatcher','pattern.constrained-retrieve','client-independent','client-independent',constraints=['Whole-map structural retrieval']);ass('mapmatcher','pattern.retrieve','client-independent','client-independent');ass('mapperator','pattern.retrieve','client-independent','client-independent')
    for rid in ('osu-autotiming','bpm-timing-analyzer','timing-analyzer'):ass(rid,'timing.estimate','client-independent','client-independent') if reg.resources[rid]['verification']!='discovered' else None
    ass('mapset-verifier','mapping.validate','other','other');ass('mv-custom-checks','mapping.validate','other','other',constraints=['MV 2.x plugin ABI; DLLs not sandboxed']);ass('lead-hiviexd-mvtaikochecks','mapping.validate','other','other',outcome='unsupported',constraints=['Plugin cannot load in MV 2.x; checks integrated'])
    ass('otr-replay','rating.reproduce','client-independent','client-independent');ass('otr-processor','rating.calculate','client-independent','client-independent');ass('revision-analyzer','mapping.revision-compare','client-independent','client-independent');ass('attempt-log-recovery','practice.attempt-log','storage-read','lazer')
    ass('rosu-pp','difficulty.calculate','upstream-derived','lazer',version='28c846b4d9366484792e27f4729cd1afa2cdeb66',constraints=['Pinned upstream source; not current parity'])
    for t in ('stable','lazer','tourney'):ass('tosu','telemetry.read','telemetry',t,constraints=['Broadcast use only; no competitive assistance'])
    for t in ('stable','lazer'):ass('danser','replay.render','file-read',t)
    ass('roxysu','storage.realm.read','storage-read','lazer');ass('open-tablet-driver','input.driver','client-independent','client-independent');ass('rosu-v2','api.client','other','api')
    for rid in ('mapperatorinator','osu-dreamer','osumapper','osut5','osu-diffusion'):ass(rid,'generation.beatmap','client-independent','client-independent')
    for t in ('stable','lazer'):
        ass('Ohdmire/osu_lazer_dedupe','storage.deduplicate','storage-write',t,constraints=['Hard links; backups and filesystem behavior not tested'])
        ass('RiaLnN/SkinForge','skin.mix','storage-read',t)
        ass('useruuuu925/osu-song-manager','storage.export','storage-read',t)
    ass('RiaLnN/lazer2stable','storage.export','storage-read','lazer');ass('RiaLnN/lazer2stable','storage.export','storage-write','stable')
    ass('X4vi3/osu-collector-lazer','storage.collection','storage-write','lazer');ass('xuan-yuan159/osulazer-collection-view','storage.realm.read','storage-read','lazer');ass('xuan-yuan159/osulazer-collection-view','storage.collection','storage-read','lazer')
    for rid in ('nkzwsn/hitsmith','notsoli/echosu'):ass(rid,'audio.hitsound','file-write','format')
    ass('RiaLnN/osu-lazer-presence','telemetry.read','telemetry','lazer',platforms=['linux'],constraints=['Hyprland window title; not general compositor support'])
    for rid in ('Curstantine/osu_helper_script','tmokenc/osu-linux-launcher','Dorkreamer/osu-updater'):ass(rid,'client.launch','other','lazer',platforms=['linux'])
    ass('caseycapetola/osu2itg','mapping.convert','file-read','format');ass('Yaetrna/osu-collection-downloader','storage.collection','storage-write','stable');ass('Wieku/rplpa','replay.decode','file-read','format');ass('Wieku/rplpa','replay.encode','file-write','format');ass('JacksonChen666/osu-lazer-room-bot','network.lobby','other','lazer')
    print('migrated',len(reg.resources),'resources;',len(reg.repos),'repositories;',sum(len(r['assertions']) for r in reg.resources.values()),'assertions')
    errors=reg.validate();print('\n'.join(errors));return bool(errors)
if __name__=='__main__':raise SystemExit(main())
