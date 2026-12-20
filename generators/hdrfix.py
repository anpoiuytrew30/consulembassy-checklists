# 19.12.2026: «Написать команде консула» в шапке главной не заезжает на эмблему и на переключатель языков
import re,sys,os
def fix(root):
    for f,ar in (('index.html',0),('en/index.html',0),('ar/index.html',1)):
        p=os.path.join(root,f)
        if not os.path.exists(p): continue
        h=open(p,encoding='utf-8').read(); n=h
        n=n.replace('position: absolute; right: 811px; top: 28px; display: flex','position: absolute; left: 104px; top: 28px; display: flex')
        n=n.replace('position: absolute; left: 811px; top: 28px; display: flex','position: absolute; right: 104px; top: 28px; display: flex')
        n=n.replace('z-index:3;left:60px;order:6"><a href="https://t.me/Consul3_bot?start=consul" target="_blank" rel="noopener" style="border:2px solid #ffffff;box-shadow:0 4px 12px rgba(27,67,136,.4);background:#1b4388;color:#ffffff;padding:11px 9px;height:40px;box-sizing:border-box;display:flex;align-items:center;border-radius:999px;font-weight:800;font-size:12.5px',
                    'z-index:3;left:54px;order:6"><a href="https://t.me/Consul3_bot?start=consul" target="_blank" rel="noopener" style="border:2px solid #ffffff;box-shadow:0 4px 12px rgba(27,67,136,.4);background:#1b4388;color:#ffffff;padding:11px 5px;height:40px;box-sizing:border-box;display:flex;align-items:center;border-radius:999px;font-weight:800;font-size:8.4px')
        n=n.replace('z-index:3;right:60px;order:6"><a href="https://t.me/Consul3_bot?start=consul" target="_blank" rel="noopener" style="border:2px solid #ffffff;box-shadow:0 4px 12px rgba(27,67,136,.4);background:#1b4388;color:#ffffff;padding:11px 9px;height:40px;box-sizing:border-box;display:flex;align-items:center;border-radius:999px;font-weight:800;font-size:12.5px',
                    'z-index:3;right:54px;order:6"><a href="https://t.me/Consul3_bot?start=consul" target="_blank" rel="noopener" style="border:2px solid #ffffff;box-shadow:0 4px 12px rgba(27,67,136,.4);background:#1b4388;color:#ffffff;padding:11px 5px;height:40px;box-sizing:border-box;display:flex;align-items:center;border-radius:999px;font-weight:800;font-size:8.4px')
        n=n.replace('padding:11px 6px;height:40px','padding:11px 5px;height:40px').replace('font-weight:800;font-size:9.5px','font-weight:800;font-size:8.4px')
        n=n.replace('background:#1b4388;color:#ffffff;padding:11px 5px;height:40px','background:#c9a85c;color:#10285c;padding:11px 5px;height:40px')
        n=n.replace('background:#1b4388;color:#ffffff;padding:16px 26px;border-radius:999px;font-weight:800;font-size:17px','background:#c9a85c;color:#10285c;padding:16px 26px;border-radius:999px;font-weight:800;font-size:17px')
        if n!=h: open(p,'w',encoding='utf-8').write(n); print('hdrfix',f)
if __name__=='__main__':
    for r in sys.argv[1:]: fix(r)
