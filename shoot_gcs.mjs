// 사이트용 GCS 화면 촬영: 헤드리스 크롬으로 로컬 GCS(데모·일반 모드)를 2400×1350으로 찍어 img/gcs_light.jpg, img/gcs_dark.jpg를 만든다.
// 위치 요청에는 응답하지 않게 해서 위치 경고·위치 확인 기록이 동작 기록에 남지 않게 한다(지도는 기본 지역).
// 테마 전환은 화면 클릭 대신 버튼에 연결된 동작을 직접 불러 동작 기록에 「LITE」「DARK」가 찍히지 않게 한다.
// 사용: node shoot_gcs.mjs [GCS 주소, 기본 http://localhost:8443/]
import { spawn, execFileSync } from 'node:child_process'
import { mkdtempSync, writeFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'

const URL_ = process.argv[2] || 'http://localhost:8443/'
const PITCH = Number(process.env.PITCH ?? 50), BEARING = Number(process.env.BEARING ?? -30) // 쿼터뷰 각도(눕힘, 돌림)
const ZOOM_IN = Number(process.env.ZOOM_IN ?? 0.7) // 쿼터뷰에서 기체가 작아 보이지 않게 더 당기는 정도
const HERE = dirname(fileURLToPath(import.meta.url))
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
const PORT = 9333
const sleep = ms => new Promise(r => setTimeout(r, ms))

const profile = mkdtempSync(join(tmpdir(), 'gcs-shot-'))
const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`,
  '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', 'about:blank'], { stdio: 'ignore' })

let ws, seq = 0
const waiting = new Map()
const send = (method, params = {}, sessionId) => new Promise((resolve, reject) => {
  const id = ++seq
  waiting.set(id, { resolve, reject })
  ws.send(JSON.stringify({ id, method, params, sessionId }))
})

try {
  let ver
  for (let i = 0; i < 50 && !ver; i++) { try { ver = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json() } catch { await sleep(200) } }
  ws = new WebSocket(ver.webSocketDebuggerUrl)
  await new Promise(r => ws.addEventListener('open', r, { once: true }))
  ws.addEventListener('message', e => {
    const m = JSON.parse(e.data)
    if (m.id && waiting.has(m.id)) { const w = waiting.get(m.id); waiting.delete(m.id); m.error ? w.reject(new Error(m.error.message)) : w.resolve(m.result) }
  })
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' })
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true })
  const s = (m, p) => send(m, p, sessionId)
  const run = async expr => { const r = await s('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error('페이지 스크립트 오류: ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text)); return r.result.value }
  await s('Page.enable')
  await s('Page.addScriptToEvaluateOnNewDocument', { source: `Object.defineProperty(navigator, 'geolocation', { configurable: true, value: { getCurrentPosition() {}, watchPosition() { return 1 }, clearWatch() {} } })` })
  await s('Emulation.setDeviceMetricsOverride', { width: 1600, height: 900, deviceScaleFactor: 1.5, mobile: false })
  await s('Page.navigate', { url: URL_ })
  await sleep(1500)
  await run(`localStorage.setItem('ndugcs.uiMode', 'normal'); localStorage.setItem('ndu-gcs.map-drone-icon.v1', 'model3d'); true`) // 최신 「일반」 화면 모드, 지도 드론 아이콘은 「3D 기체」
  await s('Page.reload')
  await sleep(9000)

  // 버튼은 보이는 글자로 찾아 누른다
  // 보이는 버튼을 먼저, 없으면 접혀 있는 버튼이라도 누른다(실기체/데모 전환 메뉴는 접혀 있다)
  const click = text => run(`(() => { const all = [...document.querySelectorAll('button')].filter(x => x.textContent.replace(/\\s+/g, " ").includes(${JSON.stringify(text)})); const b = all.find(x => x.offsetParent) || all[0]; if (!b) return false; b.click(); return true })()`)
  if (!await click('Demo')) throw new Error('데모 전환 버튼을 못 찾음')
  await sleep(6000)
  if (!await click('전체 이륙')) throw new Error('전체 이륙 버튼을 못 찾음')
  await sleep(9000)

  // 기록 없이 누르기: 버튼의 React 클릭 처리기를 직접 부른다
  const quietClick = text => run(`(() => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.replace(/\\s+/g, " ").trim() === ${JSON.stringify(text)}); if (!b) return false; const k = Object.keys(b).find(k => k.startsWith('__reactProps')); if (!k || !b[k].onClick) return false; b[k].onClick({ preventDefault() {}, stopPropagation() {}, currentTarget: b, target: b }); return true })()`)
  const shot = async (theme, file) => {
    if (!await quietClick(theme)) throw new Error('테마 버튼을 못 찾음: ' + theme)
    await quietClick('전체') // 드론 로그를 전체 보기로
    await sleep(2500)
    await run(`document.querySelectorAll('[class*="toast"] button, [class*="alert"] button[aria-label*="닫"]').forEach(b => b.click()); true`)
    await sleep(600)
    if (!await run(`!!document.querySelector('.drone_console_action') && !!document.querySelector('.drone_telemetry_gps dd')`)) throw new Error('명령 버튼판이나 가릴 좌표 칸을 못 찾음')
    const { data } = await s('Page.captureScreenshot', { format: 'png' })
    const png = join(profile, `${file}.png`)
    writeFileSync(png, Buffer.from(data, 'base64'))
    execFileSync('sips', ['-s', 'format', 'jpeg', '-s', 'formatOptions', '88', png, '--out', join(HERE, 'img', `${file}.jpg`)], { stdio: 'ignore' })
    console.log('찍음:', `img/${file}.jpg`)
  }
  // 홈페이지 공개용: 명령 버튼판은 그대로 보이고, 좌표·무선 주파수·무선 모듈 번호만 흐리게 가린다
  await run(`(() => { const st = document.createElement('style'); st.textContent = \`
    .drone_telemetry_gps dd, .node_list_frequency, [data-site-blur] { filter: blur(5px) !important; }
  \`; document.head.append(st); return true })()`)
  // 드론 로그의 무선 모듈 번호(SiK-AE29A4 같은 글자)는 클래스가 따로 없어 글자로 찾아 표시한다
  await run(`setInterval(() => document.querySelectorAll('body *').forEach(e => { if (!e.children.length && (/^SiK-[0-9A-F]{4,}$/.test(e.textContent.trim()) || /^-?\\d{1,3}\\.\\d{4,}°?$/.test(e.textContent.trim()))) e.setAttribute('data-site-blur', '') }), 300); true`)
  await sleep(800)
  // 쿼터뷰: React 내부에서 지도(maplibre) 객체를 찾아 눕히고(피치) 살짝 돌린다(방위). 3D 기체 아이콘도 같이 기운다
  // 마우스 끌기는 기체 위면 명령 메뉴, 빈 땅이면 범위 선택으로 잡혀서 쓰지 않는다
  const tilt = (pitch, bearing) => run(`(async () => {
    const el = [...document.querySelectorAll('.maplibregl-map')].sort((a, b) => b.clientWidth * b.clientHeight - a.clientWidth * a.clientHeight)[0]; const key = Object.keys(el).find(k => k.startsWith('__reactFiber'))
    const isMap = v => v && typeof v === 'object' && typeof v.easeTo === 'function' && typeof v.getPitch === 'function'
    const pick = v => isMap(v) ? v : isMap(v?.current) ? v.current : typeof v?.getMap === 'function' ? v.getMap() : typeof v?.current?.getMap === 'function' ? v.current.getMap() : null
    let map = null
    for (let f = el[key]; f && !map; f = f.return) {
      for (let h = f.memoizedState; h && !map; h = h.next) map = pick(h.memoizedState) || (Array.isArray(h.memoizedState) ? pick(h.memoizedState[0]) : null)
      map ||= pick(f.stateNode) || pick(f.ref)
    }
    if (!map) return { debug: 'no map' }
    map.jumpTo({ pitch: ${pitch}, bearing: ${bearing}, zoom: map.getZoom() + ${ZOOM_IN} })
    await new Promise(r => setTimeout(r, 1500))
    return [map.getPitch(), map.getBearing(), +map.getZoom().toFixed(2)]
  })()`)
  const angle = await tilt(PITCH, BEARING)
  if (!angle || angle.debug) throw new Error('지도 객체를 못 찾음 ' + JSON.stringify(angle))
  console.log('지도 각도(피치, 방위):', angle)
  // 두 장 모두 목록 첫 기체(G1D2 같은 번호)를 골라 상세 정보와 명령 버튼이 보이게 한다
  if (!await run(`(() => { const c = [...document.querySelectorAll('*')].find(e => !e.children.length && /^G\\d+D\\d+$/.test(e.textContent.trim())); c && c.click(); return !!c })()`)) throw new Error('기체 목록을 못 찾음')
  await sleep(1500)
  if (await run(`!!document.querySelector('[role=menu], .command_menu')`)) throw new Error('명령 메뉴가 열려 있음')
  if (!await run(`!!document.querySelector('.map_drone_3d, [class*="map_drone_3d"]')`)) throw new Error('지도에 3D 기체 아이콘이 없음')
  await shot('LITE', 'gcs_light')
  await shot('DARK', 'gcs_dark')
} finally {
  try { ws && ws.close() } catch {}
  chrome.kill()
  await sleep(500)
  rmSync(profile, { recursive: true, force: true })
}
