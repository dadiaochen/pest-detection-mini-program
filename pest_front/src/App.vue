<script>
import { initMiniProgramCloud } from './apis/cloud'

export default {
  onLaunch: function () {
    console.log('App Launch')
    // #ifdef MP-WEIXIN
    initMiniProgramCloud().catch((error) => {
      console.warn('wx.cloud init skipped:', error && error.message ? error.message : error)
    })
    // #endif
  },
  onShow: function () {
    console.log('App Show')
  },
  onHide: function () {
    console.log('App Hide')
  },
}
</script>

<style>
/*每个页面公共css */
</style>
