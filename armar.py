# Arma InstalarArkhanAO.msi con los archivos publicados del juego.
# Uso: python3 armar.py <carpeta del juego> <numero de version>
import os,sys,json,uuid,re,subprocess
from xml.sax.saxutils import quoteattr as q
A=os.path.abspath(sys.argv[1])+'/'; AQUI=os.path.dirname(os.path.abspath(__file__))+'/'; M='InstalarArkhanAO.msi'; NS=uuid.UUID('6f1d0c52-6b0a-4d0e-9a57-0a4b1e2c7d11'); G=lambda s:str(uuid.uuid5(NS,s)).upper()
FUERA={'InstalarArkhanAO.exe','INSTALAR ARKHAN AO.bat','LEEME PRIMERO.txt','manifiesto.txt','IEShims.dll','dcomp.dll','INIT/DIU.exe','INIT/Version.ini','.gitattributes','librerias/RICHTX32.OCX','MSCOMCTL.OCX','DX8VB.DLL','Graficos/Interfaces/BotonAceptarCambiarContraseña.jpg'}
tree={};n=0
for r,d,f in os.walk(A):
    if '.git' in d: d.remove('.git')
    for x in f:
        rel=os.path.relpath(os.path.join(r,x),A)
        if rel in FUERA or 'NO EN USO' in rel: continue
        t=tree
        for p in rel.split('/')[:-1]: t=t.setdefault(p,{})
        t[x]=rel; n+=1
out=[];refs=[];c=[0];conf=[]
def dir_(t,ind,ruta):
    for k in sorted(t):
        v=t[k]
        if isinstance(v,dict):
            c[0]+=1; out.append(f'{ind}<Directory Id="d{c[0]}" Name={q(k)}>'); dir_(v,ind+' ',ruta+k+'/'); out.append(ind+'</Directory>')
        else:
            c[0]+=1; i=f'f{c[0]}'; refs.append('c'+i); v=='INIT/Config.ini' and conf.append(i); ex=' NeverOverwrite="yes"' if v=='INIT/Config.ini' else ''
            out.append(f'{ind}<Component Id="c{i}" Guid="{G(v)}"{ex}><File Id="{"exe" if v.endswith("3.0.exe") else i}" Name={q(k)} Source={q(A+v)} KeyPath="yes"/></Component>')
dir_(tree,'     ','')
reg=json.load(open(AQUI+'registro.json',encoding='utf8')); R={}
for k,vs in reg.items():
    k=k.replace('\\\\','\\').replace('Software\\Classes\\','',1).replace('Wow6432Node\\','',1)
    k=re.sub(r'^Typelib',"TypeLib",k); R.setdefault(k,{})
    for l in vs:
        a,b=l.split('=',1); b=b[1:-1]
        b=re.sub(r'\\x([0-9a-f]{1,4})',lambda m:chr(int(m[1],16)),b.replace('\\\\','\\').replace('\\"','"'))
        b=re.sub(r'(?i)c:\\windows\\sys(wow64|tem32)\\?',"[SystemFolder]",b); R[k]['' if a=='@' else a.strip('"')]=b
sysc=[]
def dll(k,v): return v
def regs(ind):
    o=[]
    for k in sorted(R):
        for nm,v in R[k].items():
            o.append(f'{ind}<RegistryValue Root="HKCR" Key={q(k)} {"Name="+q(nm)+" " if nm else ""}Type="string" Value={q(v)}/>')
    return o
print(n,'archivos',sum(map(len,R.values())),'valores', {v for d in R.values() for v in d.values() if 'SystemFolder' in v or ':\\' in v})
w=f'''<?xml version="1.0" encoding="utf-8"?>
<Wix xmlns="http://schemas.microsoft.com/wix/2006/wi">
 <Product Id="*" Name="Arkhan AO" Language="1034" Codepage="1252" Version="1.2.{int(sys.argv[2])}" Manufacturer="Arkhan AO" UpgradeCode="{G('upgrade')}">
  <Package InstallerVersion="300" Compressed="yes" InstallScope="perMachine" Languages="1034" SummaryCodepage="1252" Description="Instalador de Arkhan AO" Comments="Juego Arkhan AO - https://fernicoiba-droid.github.io/"/>
  <MajorUpgrade AllowSameVersionUpgrades="yes" DowngradeErrorMessage="Ya hay una version mas nueva instalada."/>
  <Media Id="1" Cabinet="juego.cab" EmbedCab="yes"/>
  <Icon Id="icono.ico" SourceFile="{AQUI}icon.ico"/>
  <Property Id="ARPPRODUCTICON" Value="icono.ico"/>
  <Property Id="ARPURLINFOABOUT" Value="https://fernicoiba-droid.github.io/"/>
  <Property Id="ARPNOMODIFY" Value="1"/>
  <Directory Id="TARGETDIR" Name="SourceDir">
   <Directory Id="WindowsVolume">
    <Directory Id="INSTALLDIR" Name="Arkhan AO">
'''+'\n'.join(out)+f'''
     <Component Id="accesos" Guid="{G('accesos')}">
      <Shortcut Id="s1" Directory="DesktopFolder" Name="Arkhan AO" Target="[INSTALLDIR]Arkhan Ao 3.0.exe" WorkingDirectory="INSTALLDIR" Icon="icono.ico"/>
      <Shortcut Id="s2" Directory="ProgramMenuFolder" Name="Arkhan AO" Target="[INSTALLDIR]Arkhan Ao 3.0.exe" WorkingDirectory="INSTALLDIR" Icon="icono.ico"/>
      <RegistryValue Root="HKLM" Key="Software\\Arkhan AO" Name="Carpeta" Type="string" Value="[INSTALLDIR]" KeyPath="yes"/>
     </Component>
    </Directory>
   </Directory>
   <Directory Id="DesktopFolder" Name="Desktop"/>
   <Directory Id="ProgramMenuFolder" Name="Programs"/>
   <Directory Id="SystemFolder" Name="System">
    <Component Id="sys1" Guid="{G('sys1')}" Permanent="yes" SharedDllRefCount="yes"><File Id="sdx8" Name="dx8vb.dll" Source="{A}DX8VB.DLL" KeyPath="yes"/></Component>
    <Component Id="sys2" Guid="{G('sys2')}" Permanent="yes" SharedDllRefCount="yes"><File Id="smsc" Name="MSCOMCTL.OCX" Source="{A}MSCOMCTL.OCX" KeyPath="yes"/></Component>
    <Component Id="sys3" Guid="{G('sys3')}" Permanent="yes" SharedDllRefCount="yes"><File Id="sric" Name="RICHTX32.OCX" Source="{A}librerias/RICHTX32.OCX" KeyPath="yes"/></Component>
    <Component Id="sysreg" Guid="{G('sysreg')}" Permanent="yes">
     <RegistryValue Root="HKLM" Key="Software\\Arkhan AO" Name="Componentes" Type="string" Value="1" KeyPath="yes"/>
'''+'\n'.join(regs('     '))+'''
    </Component>
   </Directory>
  </Directory>
  <Feature Id="todo" Level="1" Title="Arkhan AO">
'''+'\n'.join(f'   <ComponentRef Id="{r}"/>' for r in refs+['accesos','sys1','sys2','sys3','sysreg'])+'''
  </Feature>
 </Product>
</Wix>'''
open('a.wxs','w',encoding='utf8').write(w)
subprocess.run(['wixl','-a','x86','-o',M,'a.wxs'],check=True,stderr=subprocess.DEVNULL)
def sql(q): subprocess.run(['msibuild',M,'-q',q],check=True)
# Los componentes de Windows y la configuracion del jugador no se borran al desinstalar
for x,v in (('sys1',24),('sys2',24),('sys3',24),('sysreg',20),('c'+conf[0],144)): sql(f"UPDATE Component SET Attributes={v} WHERE Component='{x}'")
vacias=[k for k in R if not R[k] and not any(o.startswith(k+chr(92)) for o in R)]
for i,k in enumerate(vacias): sql(f"INSERT INTO Registry (Registry,Root,`Key`,Name,Component_) VALUES ('k{i}',0,'{k}','+','sysreg')")

# Nombres cortos y largos, como los pide Windows
def exp(t): return subprocess.run(['msiinfo','export',M,t],capture_output=True).stdout.decode('cp1252').replace('\r\n','\n')
ok=re.compile(r"^[A-Za-z0-9_\-~!#$%&'()@^`{}]{1,8}(\.[A-Za-z0-9_\-~!#$%&'()@^`{}]{1,3})?$")
f=exp('File'); rows=f.rstrip('\n').split('\n'); usados={}; dirs={l.split('\t')[0]:l.split('\t')[2] for l in exp('Component').rstrip('\n').split('\n')[3:]}
def corto(n,k):
    b,e=os.path.splitext(n); e=re.sub(r'[^A-Za-z0-9]','',e)[:3].upper(); b=re.sub(r'[^A-Za-z0-9_]','',b).upper()
    for i in range(1,99999):
        s=f'~{i}'; c=b[:8-len(s)]+s+('.'+e if e else '')
        if c not in usados.setdefault(k,set()): usados[k].add(c); return c
for i in range(3,len(rows)):
    r=rows[i].split('\t')
    if not ok.match(r[2]): r[2]=corto(r[2],dirs[r[1]])+'|'+r[2]; rows[i]='\t'.join(r)
open('File.idt','w',encoding='cp1252',newline='').write('\r\n'.join(rows)+'\r\n')
d=exp('Directory').rstrip('\n').split('\n')
for i in range(3,len(d)):
    r=d[i].split('\t')
    if r[2] not in('SourceDir','.') and not ok.match(r[2]): r[2]=corto(r[2],'D'+r[1])+'|'+r[2]; d[i]='\t'.join(r)
open('Directory.idt','w',encoding='cp1252',newline='').write('\r\n'.join(d)+'\r\n')
s=exp('Shortcut').rstrip('\n').split('\n')
for i in range(3,len(s)):
    r=s[i].split('\t'); r[2]='ARKHAN~1|Arkhan AO'; s[i]='\t'.join(r)
open('Shortcut.idt','w',newline='').write('\r\n'.join(s)+'\r\n')
for t in('File','Directory','Shortcut'): subprocess.run(['msibuild',M,'-i',t+'.idt'],check=True)
subprocess.run(['msibuild',M,'-s','Instalador de Arkhan AO','Arkhan AO','Intel;1034','{'+str(uuid.uuid4()).upper()+'}'],check=True)
print('listo',n,'archivos')
