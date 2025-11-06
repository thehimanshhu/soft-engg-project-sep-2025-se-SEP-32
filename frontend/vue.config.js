const { defineConfig } = require('@vue/cli-service')
module.exports = defineConfig({
  transpileDependencies: true,
  configureWebpack: {
    stats: false
  },
  devServer: {
    client: {
      logging: 'error'
    }
  }
})
