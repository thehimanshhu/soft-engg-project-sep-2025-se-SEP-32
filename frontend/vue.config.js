const { defineConfig } = require('@vue/cli-service')
const CompressionPlugin = require('compression-webpack-plugin')
const { GenerateSW } = require('workbox-webpack-plugin')

module.exports = defineConfig({
  transpileDependencies: true,
  configureWebpack: {
    stats: false,
    optimization: {
      splitChunks: {
        chunks: 'all',
        cacheGroups: {
          vendor: {
            test: /[\\/]node_modules[\\/]/,
            name: 'vendors',
            chunks: 'all',
            priority: 10
          },
          tablerIcons: {
            test: /[\\/]node_modules[\\/]@tabler[\\/]/,
            name: 'tabler-icons',
            chunks: 'all',
            priority: 20
          }
        }
      }
    },
    plugins: [
      // Enable gzip compression
      new CompressionPlugin({
        algorithm: 'gzip',
        test: /\.(js|css|html|svg)$/,
        threshold: 10240, // Only compress files larger than 10KB
        minRatio: 0.8
      }),
      // Generate service worker for caching
      new GenerateSW({
        clientsClaim: true,
        skipWaiting: true,
        // Cache static assets
        runtimeCaching: [
          {
            urlPattern: /\.(?:png|jpg|jpeg|svg|gif|webp)$/,
            handler: 'CacheFirst',
            options: {
              cacheName: 'images',
              expiration: {
                maxEntries: 50,
                maxAgeSeconds: 60 * 60 * 24 * 30, // 30 days
              },
            },
          },
        ],
      })
    ]
  },
  devServer: {
    client: {
      logging: 'error'
    }
  },
  // Enable production optimizations
  productionSourceMap: false,
  css: {
    extract: true,
    sourceMap: false
  }
})
