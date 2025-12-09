import { defineStore } from 'pinia'
import { ref } from 'vue'
import { learningApi } from '@/api/learning'

export const useLearningStore = defineStore('learning', () => {
    // 状态
    const dailyTask = ref(null)
    const todos = ref([])
    const todayReviewWords = ref([])

    // 方法
    const fetchDailyTask = async () => {
        try {
            dailyTask.value = await learningApi.getDailyTask()
        } catch (error) {
            console.error('获取每日任务失败', error)
        }
    }

    const fetchTodos = async () => {
        try {
            todos.value = await learningApi.getTodos()
        } catch (error) {
            console.error('获取待办事项失败', error)
        }
    }

    const addTodo = async (content) => {
        try {
            const newTodo = await learningApi.createTodo({ content })
            todos.value.push(newTodo)
            return { success: true }
        } catch (error) {
            return { success: false, message: '添加失败' }
        }
    }

    const toggleTodo = async (todoId, isCompleted) => {
        try {
            await learningApi.updateTodo(todoId, { is_completed: isCompleted })
            const todo = todos.value.find(t => t.id === todoId)
            if (todo) {
                todo.is_completed = isCompleted
            }
        } catch (error) {
            console.error('更新失败', error)
        }
    }

    const deleteTodo = async (todoId) => {
        try {
            await learningApi.deleteTodo(todoId)
            todos.value = todos.value.filter(t => t.id !== todoId)
        } catch (error) {
            console.error('删除失败', error)
        }
    }

    const checkIn = async () => {
        try {
            const result = await learningApi.checkIn()
            return { success: true, streakDays: result.streak_days }
        } catch (error) {
            return { success: false, message: '打卡失败' }
        }
    }

    return {
        dailyTask,
        todos,
        todayReviewWords,
        fetchDailyTask,
        fetchTodos,
        addTodo,
        toggleTodo,
        deleteTodo,
        checkIn
    }
})
