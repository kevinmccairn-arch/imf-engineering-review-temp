import numpy as np,csv
rows=[r for name in ('direct','retention') for r in csv.DictReader(open(name+'.csv')) if (name=='direct')==(r['model']=='adaptive')]
assert len(rows)==72
with open('all.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
with open('tables.md','w') as f:
 for model in ('adaptive','orth'):
    for noise in ('0','0.001'):
        print('###',model,'with noise SD',noise,file=f)
        print('\n| Steps | MSE | Cosine | Condition |\n|---:|---:|---:|---:|',file=f)
        for h in (64,256,1024,4096,16384,65536):
            sub=[r for r in rows if r['model']==model and int(r['steps'])==h and r['noise']==noise]
            assert len(sub)==3
            print('|',h,'|',*[f"{np.median([float(r[k]) for r in sub]):.4g} |" for k in ('mse','cosine','condition')],file=f)
        print(file=f)
print('zero baseline',np.mean(np.load('adaptive0.npz')['x']**2))
for m in ('mid','sep'):
 sub=[r for r in csv.DictReader(open('ham.csv')) if r['model']==m]
 print(m,max(float(r['step_defect']) for r in sub),np.median([float(r['MSE16']) for r in sub if r['updates']=='0']))
