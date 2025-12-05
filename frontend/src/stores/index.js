import { createPinia } from "pinia"
import { createCachePlugin } from "./plugins/cachePlugin"

const pinia = createPinia()

// Register cache plugin globally (10 second TTL)
pinia.use(createCachePlugin(10000))

export default pinia