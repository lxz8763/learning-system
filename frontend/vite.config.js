import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

export default defineConfig(({ mode }) => {
    // 加载环境变量
    const env = loadEnv(mode, process.cwd())

    return {
        plugins: [vue()],
        resolve: {
            alias: {
                '@': resolve(__dirname, 'src')
            }
        },
        server: {
            port: 5173,
            proxy: {
                '/api': {
                    target: env.VITE_API_BASE_URL || 'http://localhost:8000',
                    changeOrigin: true
                }
            }
        },
        // 生产环境配置
        build: {
            outDir: 'dist',
            assetsDir: 'assets',
            // GitHub Pages 部署时需要设置 base
            // 如果仓库名是 learning-system，则设置为 '/learning-system/'
            // 如果使用自定义域名或根路径部署，设置为 '/'
            base: mode === 'production' ? '/' : '/',
            rollupOptions: {
                output: {
                    manualChunks: {
                        'element-plus': ['element-plus'],
                        'vue-vendor': ['vue', 'vue-router', 'pinia']
                    }
                }
            }
        }
    }
})
