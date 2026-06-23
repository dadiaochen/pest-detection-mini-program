const fs = require('fs')
const path = require('path')

const projectRoot = path.resolve(__dirname, '..')
const sourceDir = path.join(projectRoot, 'cloudfunctions')
const targetRoot = path.join(projectRoot, 'dist', 'build', 'mp-weixin')
const targetDir = path.join(targetRoot, 'cloudfunctions')
const projectConfigPath = path.join(targetRoot, 'project.config.json')

function ensureCloudfunctionRoot(configPath) {
  if (!fs.existsSync(configPath)) return

  const content = fs.readFileSync(configPath, 'utf8')
  const config = JSON.parse(content)
  config.cloudfunctionRoot = 'cloudfunctions/'
  fs.writeFileSync(configPath, `${JSON.stringify(config, null, 2)}\n`, 'utf8')
}

if (!fs.existsSync(sourceDir)) {
  process.exit(0)
}

fs.rmSync(targetDir, { recursive: true, force: true })
fs.mkdirSync(targetRoot, { recursive: true })
fs.cpSync(sourceDir, targetDir, { recursive: true })
ensureCloudfunctionRoot(projectConfigPath)

console.log(`Cloud functions synced to ${targetDir}`)
