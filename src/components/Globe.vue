<template>
  <div ref="container" class="globe-wrap"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as THREE from 'three'

const props = defineProps({
  latitude: { type: Number, default: 0 },
  longitude: { type: Number, default: 0 },
  points: { type: Array, default: () => [] },
  arcColor: { type: String, default: '#4a9e5c' },
})

const container = ref(null)
let scene, camera, renderer, earth, cloudSphere, atmosphere
let pointGroup, arcGroup
let animFrame
let targetRotY = 0
let targetRotX = 0
let currentRotY = 0
let currentRotX = 0
let isDragging = false
let dragStartX = 0
let dragStartY = 0
let dragStartRotY = 0
let dragStartRotX = 0

function latLngToVec3(lat, lng, radius) {
  const phi = (90 - lat) * (Math.PI / 180)
  const theta = (lng + 180) * (Math.PI / 180)
  return new THREE.Vector3(
    -radius * Math.sin(phi) * Math.cos(theta),
    radius * Math.cos(phi),
    radius * Math.sin(phi) * Math.sin(theta)
  )
}

function loadTexture(url) {
  const loader = new THREE.TextureLoader()
  return new Promise((resolve) => {
    loader.load(url, (texture) => resolve(texture), undefined, () => resolve(null))
  })
}

function createAtmosphere() {
  const vertShader = `
    varying vec3 vNormal;
    varying vec3 vPosition;
    void main() {
      vNormal = normalize(normalMatrix * normal);
      vPosition = (modelViewMatrix * vec4(position, 1.0)).xyz;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `
  const fragShader = `
    varying vec3 vNormal;
    varying vec3 vPosition;
    void main() {
      vec3 viewDir = normalize(-vPosition);
      float rim = 1.0 - max(0.0, dot(viewDir, vNormal));
      float intensity = pow(rim, 4.0) * 0.5;
      vec3 color = mix(vec3(0.3, 0.6, 0.9), vec3(0.5, 0.8, 1.0), rim);
      gl_FragColor = vec4(color, intensity * 0.15);
    }
  `
  const geo = new THREE.SphereGeometry(2.08, 64, 64)
  const mat = new THREE.ShaderMaterial({
    vertexShader: vertShader,
    fragmentShader: fragShader,
    blending: THREE.AdditiveBlending,
    side: THREE.FrontSide,
    transparent: true,
    depthWrite: false,
  })
  return new THREE.Mesh(geo, mat)
}

function createNetworkArcs(points, arcColor) {
  const group = new THREE.Group()
  if (!points || points.length < 2) return group

  const baseColor = new THREE.Color(arcColor || '#4a9e5c')
  const RADIUS = 2.02

  function slerpSurface(lat1, lng1, lat2, lng2, t) {
    const p1 = latLngToVec3(lat1, lng1, RADIUS).normalize()
    const p2 = latLngToVec3(lat2, lng2, RADIUS).normalize()
    const dot = Math.max(-1, Math.min(1, p1.dot(p2)))
    const omega = Math.acos(dot)
    if (omega < 0.001) return p1.clone().multiplyScalar(RADIUS)
    const sinOmega = Math.sin(omega)
    const a = Math.sin((1 - t) * omega) / sinOmega
    const b = Math.sin(t * omega) / sinOmega
    const result = new THREE.Vector3(
      p1.x * a + p2.x * b,
      p1.y * a + p2.y * b,
      p1.z * a + p2.z * b,
    )
    return result.multiplyScalar(RADIUS)
  }

  const connections = []
  for (let i = 0; i < points.length; i++) {
    for (let j = i + 1; j < points.length; j++) {
      connections.push({ i, j })
    }
  }

  const limited = connections.slice(0, 8)

  limited.forEach(({ i, j }) => {
    const p1 = points[i]
    const p2 = points[j]

    const segments = 36
    const curvePoints = []
    for (let s = 0; s <= segments; s++) {
      curvePoints.push(slerpSurface(p1.lat, p1.lng, p2.lat, p2.lng, s / segments))
    }

    const curve = new THREE.CatmullRomCurve3(curvePoints, false)

    // Very thin geodesic arc
    const tubeGeo = new THREE.TubeGeometry(curve, segments, 0.003, 4, false)
    const tubeMat = new THREE.MeshBasicMaterial({
      color: baseColor,
      transparent: true,
      opacity: 0.2,
      depthWrite: false,
      depthTest: false,
    })
    group.add(new THREE.Mesh(tubeGeo, tubeMat))
  })

  return group
}

function createDistributionPoints(points) {
  const group = new THREE.Group()
  if (!points || !points.length) return group

  const greenColor = new THREE.Color('#4a9e5c')
  const softGreen = new THREE.Color('#7bc67e')
  const warmWhite = new THREE.Color('#f0f5f0')

  // Green hotspot texture
  const hotCanvas = document.createElement('canvas')
  hotCanvas.width = 64
  hotCanvas.height = 64
  const ctx = hotCanvas.getContext('2d')

  ctx.clearRect(0, 0, 64, 64)
  const cx = 32, cy = 32
  const grad = ctx.createRadialGradient(cx, cy, 0, cx, cy, 32)
  grad.addColorStop(0, 'rgba(120, 198, 126, 0.9)')
  grad.addColorStop(0.2, 'rgba(74, 158, 92, 0.6)')
  grad.addColorStop(0.5, 'rgba(74, 158, 92, 0.2)')
  grad.addColorStop(1, 'rgba(74, 158, 92, 0)')
  ctx.fillStyle = grad
  ctx.fillRect(0, 0, 64, 64)

  const hotTex = new THREE.CanvasTexture(hotCanvas)

  points.forEach((p, idx) => {
    const pos = latLngToVec3(p.lat, p.lng, 2.03)

    // Soft green hotspot glow
    const glowMat = new THREE.SpriteMaterial({
      map: hotTex,
      transparent: true,
      opacity: 0.6,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
      depthTest: false,
    })
    const glow = new THREE.Sprite(glowMat)
    glow.position.copy(pos)
    glow.scale.set(0.18, 0.18, 1)
    glow.userData.twinklePhase = idx * 1.7 + Math.random() * 3
    glow.userData.twinkleSpeed = 1.2 + Math.random() * 1.5
    glow.userData.type = 'twinkle'
    group.add(glow)

    // Core dot
    const dotGeo = new THREE.SphereGeometry(0.015, 8, 8)
    const dotMat = new THREE.MeshBasicMaterial({
      color: warmWhite,
      depthWrite: false,
      depthTest: false,
    })
    const dot = new THREE.Mesh(dotGeo, dotMat)
    dot.position.copy(pos)
    group.add(dot)

    // Outer ring pulse
    const ringGeo = new THREE.RingGeometry(0.025, 0.038, 16)
    const ringMat = new THREE.MeshBasicMaterial({
      color: softGreen,
      transparent: true,
      opacity: 0.25,
      side: THREE.DoubleSide,
      depthWrite: false,
      depthTest: false,
    })
    const ring = new THREE.Mesh(ringGeo, ringMat)
    ring.position.copy(pos)
    ring.lookAt(new THREE.Vector3(0, 0, 0))
    ring.userData.twinklePhase = idx * 2.1
    ring.userData.twinkleSpeed = 0.6 + Math.random() * 0.8
    ring.userData.type = 'ringPulse'
    group.add(ring)
  })

  return group
}

async function setupScene() {
  const w = container.value.clientWidth
  const h = container.value.clientHeight

  scene = new THREE.Scene()
  camera = new THREE.PerspectiveCamera(45, w / h, 0.1, 100)
  // Camera higher, closer — shows top 60% of globe
  camera.position.z = 4.0
  camera.position.y = 1.2

  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true })
  renderer.setSize(w, h)
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
  renderer.setClearColor(0x000000, 0)
  container.value.appendChild(renderer.domElement)

  const ambientLight = new THREE.AmbientLight(0xffffff, 1.0)
  scene.add(ambientLight)
  const sunLight = new THREE.DirectionalLight(0xffffff, 1.2)
  sunLight.position.set(3, 2, 5)
  scene.add(sunLight)
  const fillLight = new THREE.DirectionalLight(0xeef0ff, 0.5)
  fillLight.position.set(-3, -1, -3)
  scene.add(fillLight)

  const earthTex = await loadTexture('/textures/earth-new.png')
  if (earthTex) {
    earthTex.colorSpace = THREE.SRGBColorSpace
  }

  const earthGeo = new THREE.SphereGeometry(2, 128, 128)
  const earthMat = new THREE.MeshStandardMaterial({
    map: earthTex,
    roughness: 0.7,
    metalness: 0.05,
  })
  earth = new THREE.Mesh(earthGeo, earthMat)
  scene.add(earth)

  atmosphere = createAtmosphere()
  scene.add(atmosphere)

  pointGroup = createDistributionPoints(props.points)
  scene.add(pointGroup)

  arcGroup = createNetworkArcs(props.points, props.arcColor)
  scene.add(arcGroup)

  targetRotY = -props.longitude * Math.PI / 180
  const initLat = Math.max(-70, Math.min(70, props.latitude))
  targetRotX = -(initLat * Math.PI / 180) * 0.6
  currentRotY = targetRotY
  currentRotX = targetRotX
  earth.rotation.y = currentRotY
  earth.rotation.x = currentRotX
  if (cloudSphere) {
    cloudSphere.rotation.y = currentRotY
    cloudSphere.rotation.x = currentRotX
  }
  atmosphere.rotation.y = currentRotY
  atmosphere.rotation.x = currentRotX
  pointGroup.rotation.y = currentRotY
  pointGroup.rotation.x = currentRotX
  arcGroup.rotation.y = currentRotY
  arcGroup.rotation.x = currentRotX
}

function animate() {
  animFrame = requestAnimationFrame(animate)

  currentRotY += (targetRotY - currentRotY) * 0.035
  currentRotX += (targetRotX - currentRotX) * 0.035

  earth.rotation.y = currentRotY
  earth.rotation.x = currentRotX
  if (cloudSphere) {
    cloudSphere.rotation.y = currentRotY + Date.now() * 0.00003
    cloudSphere.rotation.x = currentRotX
  }
  atmosphere.rotation.y = currentRotY
  atmosphere.rotation.x = currentRotX

  const time = Date.now() * 0.001

  if (pointGroup) {
    pointGroup.children.forEach((child) => {
      if (child.userData.type === 'twinkle') {
        const phase = child.userData.twinklePhase
        const speed = child.userData.twinkleSpeed
        const t = Math.sin(time * speed + phase)
        const t2 = Math.sin(time * speed * 0.7 + phase + 1.3)
        const flicker = Math.max(0, t) * 0.7 + Math.max(0, t2) * 0.3
        child.material.opacity = 0.3 + 0.5 * flicker
        const ss = 0.14 + 0.06 * flicker
        child.scale.set(ss, ss, 1)
      }
      if (child.userData.type === 'ringPulse') {
        const phase = child.userData.twinklePhase
        const speed = child.userData.twinkleSpeed
        const flicker = Math.max(0, Math.sin(time * speed + phase))
        child.material.opacity = 0.08 + 0.2 * flicker
        const rs = 0.025 + 0.02 * flicker
        child.scale.set(rs / 0.025, rs / 0.025, 1)
      }
    })
    pointGroup.rotation.y = currentRotY
    pointGroup.rotation.x = currentRotX
  }

  if (arcGroup) {
    arcGroup.rotation.y = currentRotY
    arcGroup.rotation.x = currentRotX
  }

  renderer.render(scene, camera)
}

function handleResize() {
  if (!container.value || !renderer) return
  const w = container.value.clientWidth
  const h = container.value.clientHeight
  camera.aspect = w / h
  camera.updateProjectionMatrix()
  renderer.setSize(w, h)
}

watch(() => [props.latitude, props.longitude], ([lat, lng]) => {
  targetRotY = -lng * Math.PI / 180
  const clampedLat = Math.max(-70, Math.min(70, lat))
  targetRotX = -(clampedLat * Math.PI / 180) * 0.6
})

watch(() => props.points, (newPoints) => {
  if (pointGroup) scene.remove(pointGroup)
  if (arcGroup) scene.remove(arcGroup)
  pointGroup = createDistributionPoints(newPoints)
  scene.add(pointGroup)
  arcGroup = createNetworkArcs(newPoints, props.arcColor)
  scene.add(arcGroup)
  pointGroup.rotation.y = currentRotY
  pointGroup.rotation.x = currentRotX
  arcGroup.rotation.y = currentRotY
  arcGroup.rotation.x = currentRotX
}, { deep: true })

onMounted(async () => {
  await nextTick()
  await setupScene()
  animate()
  window.addEventListener('resize', handleResize)

  const el = container.value
  el.addEventListener('mousedown', onDragStart)
  el.addEventListener('mousemove', onDragMove)
  el.addEventListener('mouseup', onDragEnd)
  el.addEventListener('mouseleave', onDragEnd)
  el.addEventListener('touchstart', onDragStart, { passive: true })
  el.addEventListener('touchmove', onDragMove, { passive: true })
  el.addEventListener('touchend', onDragEnd)
})

function onDragStart(e) {
  isDragging = true
  const pos = e.touches ? e.touches[0] : e
  dragStartX = pos.clientX
  dragStartY = pos.clientY
  dragStartRotY = targetRotY
  dragStartRotX = targetRotX
}

function onDragMove(e) {
  if (!isDragging) return
  const pos = e.touches ? e.touches[0] : e
  const dx = pos.clientX - dragStartX
  const dy = pos.clientY - dragStartY
  targetRotY = dragStartRotY + dx * 0.005
  targetRotX = Math.max(-1.2, Math.min(1.2, dragStartRotX + dy * 0.005))
}

function onDragEnd() {
  isDragging = false
}

onUnmounted(() => {
  cancelAnimationFrame(animFrame)
  window.removeEventListener('resize', handleResize)
  const el = container.value
  if (el) {
    el.removeEventListener('mousedown', onDragStart)
    el.removeEventListener('mousemove', onDragMove)
    el.removeEventListener('mouseup', onDragEnd)
    el.removeEventListener('mouseleave', onDragEnd)
    el.removeEventListener('touchstart', onDragStart)
    el.removeEventListener('touchmove', onDragMove)
    el.removeEventListener('touchend', onDragEnd)
  }
  if (renderer) {
    renderer.dispose()
    if (el && renderer.domElement.parentNode === el) {
      el.removeChild(renderer.domElement)
    }
  }
})
</script>

<style scoped>
.globe-wrap {
  width: 100%;
  height: 100%;
}
</style>
