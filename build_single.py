# 초안(index.html)을 사진·3D 모형까지 넣은 HTML 한 파일로 묶는다. 실행: python3 build_single.py
import base64, os, re, sys
D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(D, 'index.html'), encoding='utf-8').read()
def data_uri(rel):
    ext = rel.rsplit('.', 1)[1].lower()
    mime = {'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'png': 'image/png', 'svg': 'image/svg+xml'}[ext]
    return f'data:{mime};base64,' + base64.b64encode(open(os.path.join(D, rel), 'rb').read()).decode()
used = sorted(set(re.findall(r'(?:src|href)="(img/[^"]+)"', src)))
for rel in used:
    uri = data_uri(rel)
    src = src.replace(f'src="{rel}"', f'src="{uri}"').replace(f'href="{rel}"', f'href="{uri}"')
# 3D 모형은 파일로 열어도 읽히도록 글자로 바꿔 넣고, 불러오기 대신 바로 해석한다
glb = base64.b64encode(open(os.path.join(D, 'model/ndu_drone.glb'), 'rb').read()).decode()
old = "new GLTFLoader().load('model/ndu_drone.glb', (gltf) => {"
assert src.count(old) == 1, '3D 불러오기 줄을 찾지 못함'
src = src.replace(old, "const GLB = Uint8Array.from(atob('" + glb + "'), (c) => c.charCodeAt(0)).buffer;\n\t\tnew GLTFLoader().parse(GLB, '', (gltf) => {")
old2 = "}, undefined, () => { stage.dataset.ready = 'fail'; });"
assert src.count(old2) == 1, '3D 실패 처리 줄을 찾지 못함'
src = src.replace(old2, "}, () => { stage.dataset.ready = 'fail'; });")
left = re.findall(r'(?:src|href)="(?:img|model)/', src)
assert not left, f'로컬 경로가 남음: {left}'
out = os.path.join(D, 'dist', '앤듀소프트_드론사이트_초안.html')
open(out, 'w', encoding='utf-8').write(src)
print('만듦', out, f'{os.path.getsize(out)/1048576:.1f}MB', '넣은 이미지', used)
