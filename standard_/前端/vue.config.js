const { defineConfig } = require('@vue/cli-service')
module.exports = defineConfig({
  transpileDependencies: true,
  devServer: {
    open: true,
    host: 'localhost',
    port: 5561,
    proxy: {
        '/': {
            target: 'http://127.0.0.1:5561',    //2
            changOrigin: true,
            pathRewrite: {    //3
                '^/api': ''
            }
        }
    }
  }
})