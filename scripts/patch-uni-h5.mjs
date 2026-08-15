import { readFileSync, writeFileSync } from 'node:fs'
import { resolve } from 'node:path'

const runtimePath = resolve('node_modules/@dcloudio/uni-h5-vue/dist/vue.runtime.esm.js')
const source = readFileSync(runtimePath, 'utf8')
const before = 'def(children, "_", type);'
const after = 'def(children, "_", type, true);'

if (source.includes(after)) {
  console.log('uni-h5 slot compatibility patch already applied')
} else if (source.includes(before)) {
  writeFileSync(runtimePath, source.replace(before, after), 'utf8')
  console.log('applied uni-h5 slot compatibility patch')
} else {
  throw new Error('uni-h5 runtime changed; review the slot compatibility patch')
}
