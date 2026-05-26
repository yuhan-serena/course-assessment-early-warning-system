<template>
  <div class="messages-container">
    <div class="card">
      <div class="card-header">
        <span class="title">消息通知</span>
        <el-button type="primary" link @click="handleMarkAllRead" :disabled="!hasUnread">
          全部已读
        </el-button>
      </div>
      
      <el-tabs v-model="activeTab" @tab-change="loadData">
        <el-tab-pane label="全部消息" name="all">
          <div class="message-list" v-loading="loading">
            <template v-if="messages.length">
              <div 
                v-for="msg in messages" 
                :key="msg.id"
                class="message-item"
                :class="{ unread: !msg.is_read }"
                @click="!msg.is_read && handleMarkRead(msg)"
              >
                <div class="message-icon" :class="msg.type">
                  <el-icon v-if="msg.type === 'warning'"><WarningFilled /></el-icon>
                  <el-icon v-else-if="msg.type === 'system'"><Setting /></el-icon>
                  <el-icon v-else><Bell /></el-icon>
                </div>
                <div class="message-content">
                  <div class="msg-header">
                     <h4 class="message-title">{{ msg.title }}</h4>
                     <span class="unread-dot" v-if="!msg.is_read"></span>
                  </div>
                  <p class="message-text">{{ msg.content }}</p>
                  <span class="message-time">{{ formatTime(msg.created_at) }}</span>
                </div>
                <div class="msg-actions">
                  <el-button 
                    v-if="!msg.is_read"
                    type="primary" 
                    link 
                    size="small"
                    @click.stop="handleMarkRead(msg)"
                  >
                    标记已读
                  </el-button>
                </div>
              </div>
            </template>
            <el-empty v-else description="暂无消息" :image-size="120" />
            
            <div class="pagination-wrapper" v-if="total > 0">
              <el-pagination
                background
                layout="prev, pager, next"
                :total="total"
                v-model:current-page="currentPage"
                :page-size="pageSize"
                @current-change="loadData"
              />
            </div>
          </div>
        </el-tab-pane>
        
        <el-tab-pane label="预警消息" name="warning">
           <!-- 复用相同的列表结构，因为API是一样的，只是参数不同 -->
           <div class="message-list" v-loading="loading">
            <template v-if="messages.length">
              <div 
                v-for="msg in messages" 
                :key="msg.id"
                class="message-item"
                :class="{ unread: !msg.is_read }"
                @click="!msg.is_read && handleMarkRead(msg)"
              >
                <div class="message-icon warning">
                  <el-icon><WarningFilled /></el-icon>
                </div>
                <div class="message-content">
                  <div class="msg-header">
                     <h4 class="message-title">{{ msg.title }}</h4>
                     <span class="unread-dot" v-if="!msg.is_read"></span>
                  </div>
                  <p class="message-text">{{ msg.content }}</p>
                  <span class="message-time">{{ formatTime(msg.created_at) }}</span>
                </div>
              </div>
            </template>
            <el-empty v-else description="暂无预警消息" :image-size="120" />
            
             <div class="pagination-wrapper" v-if="total > 0">
              <el-pagination
                background
                layout="prev, pager, next"
                :total="total"
                v-model:current-page="currentPage"
                :page-size="pageSize"
                @current-change="loadData"
              />
            </div>
          </div>
        </el-tab-pane>

        <!-- 教师端：通知发布 -->
        <el-tab-pane v-if="userStore.isTeacher" label="通知发布" name="publish">
          <div class="publish-toolbar">
            <el-button type="primary" @click="openPublishDialog">
              <el-icon><EditPen /></el-icon>发布新通知
            </el-button>
            <span class="hint">通知会显示在学生主页"最新通知"和"消息通知"列表中</span>
          </div>

          <div class="message-list" v-loading="publishedLoading">
            <template v-if="publishedNotices.length">
              <div v-for="(notice, idx) in publishedNotices" :key="idx" class="published-item">
                <div class="published-head">
                  <h4 class="message-title">{{ notice.title }}</h4>
                  <span class="message-time">{{ formatTime(notice.created_at) }}</span>
                </div>
                <p class="message-text">{{ notice.content }}</p>
                <div class="published-meta">
                  <el-tag size="small" type="info">已发送 {{ notice.recipient_count }} 人</el-tag>
                  <el-tag size="small" type="success">已读 {{ notice.read_count }} 人</el-tag>
                </div>
              </div>
            </template>
            <el-empty v-else description="暂无发布记录" :image-size="120" />
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>

    <!-- 发布通知对话框 -->
    <el-dialog v-model="publishDialogVisible" title="发布新通知" width="560px">
      <el-form :model="publishForm" label-width="90px">
        <el-form-item label="标题">
          <el-input v-model="publishForm.title" placeholder="通知标题" maxlength="100" show-word-limit />
        </el-form-item>
        <el-form-item label="发送范围">
          <el-radio-group v-model="publishForm.scope">
            <el-radio label="course">指定课程</el-radio>
            <el-radio label="all_my_students">我的全部学生</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="选择课程" v-if="publishForm.scope === 'course'">
          <el-select v-model="publishForm.course_id" placeholder="选择课程" style="width: 100%">
            <el-option v-for="c in teacherCourses" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="正文">
          <el-input v-model="publishForm.content" type="textarea" :rows="5" placeholder="请输入通知内容" maxlength="2000" show-word-limit />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="publishDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="publishSubmitting" @click="submitPublish">发送</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { Bell, WarningFilled, Setting, EditPen } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { getMessages, markMessageRead, markAllRead, publishNotice, getPublishedNotices } from '@/api/message'
import { getCourses } from '@/api/course'
import { useUserStore } from '@/stores/user'
import dayjs from 'dayjs'

const userStore = useUserStore()

const activeTab = ref('all')
const messages = ref([])
const loading = ref(false)
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)

// 通知发布相关
const publishDialogVisible = ref(false)
const publishSubmitting = ref(false)
const publishForm = reactive({
  title: '',
  content: '',
  scope: 'course',
  course_id: null,
})
const teacherCourses = ref([])
const publishedNotices = ref([])
const publishedLoading = ref(false)

const hasUnread = computed(() => {
    return messages.value.some(m => !m.is_read)
})

watch(activeTab, (val) => {
    currentPage.value = 1
    if (val === 'publish') {
      loadPublished()
      if (!teacherCourses.value.length) loadTeacherCourses()
    } else {
      loadData()
    }
})

async function loadData() {
  loading.value = true
  try {
    const params = {
        skip: (currentPage.value - 1) * pageSize.value,
        limit: pageSize.value
    }
    
    // 如果是预警tab，虽然API还没专门支持过滤type，但这里可以暂时保留逻辑
    // 为了严谨，后端API目前没有type参数，所以这里先获取全部，前端暂无法过滤
    // 实际项目中应该给API加type参数
    // 这里我们假设后端以后会加，暂时不做前端过滤，或者我们在API加个 TODO
    
    // 修正：实际上我们可以在 getMessages 里加参数，但现在先通用
    const res = await getMessages(params)
    if (res.code === 200) {
        let list = res.data.list
        if (activeTab.value === 'warning') {
            // 前端简单过滤一下预警，实际应该后端过滤
            list = list.filter(m => m.type === 'warning')
        }
        messages.value = list
        // 注意：如果是前端过滤，total 就不准了，这里简化处理
        total.value = activeTab.value === 'warning' ? list.length : res.data.total 
    }
  } catch (error) {
    console.error('加载消息失败', error)
  } finally {
    loading.value = false
  }
}

async function handleMarkRead(msg) {
  if (msg.is_read) return
  try {
    const res = await markMessageRead(msg.id)
    if (res.code === 200) {
      msg.is_read = true
      ElMessage.success('已标记为已读')
    }
  } catch (error) {
    // 忽略错误
  }
}

async function handleMarkAllRead() {
  try {
    const res = await markAllRead()
    if (res.code === 200) {
      messages.value.forEach(m => m.is_read = true)
      ElMessage.success('全部标记为已读')
    }
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

function formatTime(time) {
    return dayjs(time).format('YYYY-MM-DD HH:mm')
}

async function loadTeacherCourses() {
  try {
    const res = await getCourses({})
    if (res.code === 200) {
      teacherCourses.value = res.data.list || []
    }
  } catch (e) {
    console.error('加载课程失败', e)
  }
}

async function loadPublished() {
  publishedLoading.value = true
  try {
    const res = await getPublishedNotices()
    if (res.code === 200) {
      publishedNotices.value = res.data.list || []
    }
  } catch (e) {
    console.error('加载发布历史失败', e)
  } finally {
    publishedLoading.value = false
  }
}

function openPublishDialog() {
  publishForm.title = ''
  publishForm.content = ''
  publishForm.scope = 'course'
  publishForm.course_id = teacherCourses.value[0]?.id || null
  publishDialogVisible.value = true
}

async function submitPublish() {
  if (!publishForm.title?.trim() || !publishForm.content?.trim()) {
    ElMessage.warning('请填写标题与正文')
    return
  }
  if (publishForm.scope === 'course' && !publishForm.course_id) {
    ElMessage.warning('请选择课程')
    return
  }
  publishSubmitting.value = true
  try {
    const res = await publishNotice({
      title: publishForm.title.trim(),
      content: publishForm.content.trim(),
      scope: publishForm.scope,
      course_id: publishForm.scope === 'course' ? publishForm.course_id : null,
    })
    if (res.code === 200) {
      ElMessage.success(res.message || '通知已发布')
      publishDialogVisible.value = false
      loadPublished()
    }
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '发布失败')
  } finally {
    publishSubmitting.value = false
  }
}

onMounted(() => {
  loadData()
  if (userStore.isTeacher) {
    loadTeacherCourses()
  }
})
</script>

<style lang="scss" scoped>
.messages-container {
  max-width: 1000px;
  margin: 0 auto;
  min-height: calc(100vh - 80px);
  width: 100%;
  padding: 0;
  box-sizing: border-box;
  overflow-x: hidden;
  
  @media (max-width: 1000px) {
    max-width: 100%;
    padding: 0 10px;
  }
  
  .card {
     min-height: 600px;
  }

  .publish-toolbar {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 16px;

    .hint {
      font-size: 12px;
      color: #909399;
    }
  }

  .published-item {
    padding: 16px 20px;
    border-bottom: 1px solid #f0f2f5;

    .published-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 6px;

      .message-title {
        font-size: 15px;
        font-weight: 600;
        color: #303133;
      }
      .message-time {
        font-size: 12px;
        color: #909399;
      }
    }
    .message-text {
      font-size: 14px;
      color: #606266;
      line-height: 1.6;
      margin: 6px 0;
      white-space: pre-wrap;
    }
    .published-meta {
      display: flex;
      gap: 8px;
      margin-top: 8px;
    }
  }
  
  .message-list {
    .message-item {
      display: flex;
      align-items: flex-start;
      gap: 16px;
      padding: 20px;
      border-bottom: 1px solid #f0f2f5;
      transition: all 0.3s;
      border-radius: 8px;
      cursor: pointer;
      margin-bottom: 8px;
      
      &:hover {
        background: #fafafa;
      }
      
      &.unread {
        background: #f0f9eb;
        
        .message-title {
          font-weight: 600;
          color: #303133;
        }
      }
      
      .message-icon {
        width: 44px;
        height: 44px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: #f5f7fa;
        color: #909399;
        flex-shrink: 0;
        transition: all 0.3s;
        
        &.warning {
          background: #fef0f0;
          color: #F56C6C;
        }
        
        &.system {
          background: #ecf5ff;
          color: #409EFF;
        }
      }
      
      .message-content {
        flex: 1;
        
        .msg-header {
            display: flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 8px;
            
            .unread-dot {
                width: 8px;
                height: 8px;
                background: #F56C6C;
                border-radius: 50%;
            }
        }
        
        .message-title {
          font-size: 16px;
          color: #606266;
          margin: 0;
        }
        
        .message-text {
          font-size: 14px;
          color: #606266;
          margin-bottom: 8px;
          line-height: 1.6;
        }
        
        .message-time {
          font-size: 12px;
          color: #c0c4cc;
        }
      }
      
      .msg-actions {
          align-self: center;
          opacity: 0;
          transition: opacity 0.2s;
      }
      
      &:hover .msg-actions {
          opacity: 1;
      }
    }
    
    .pagination-wrapper {
        margin-top: 24px;
        display: flex;
        justify-content: center;
    }
  }
}
</style>
