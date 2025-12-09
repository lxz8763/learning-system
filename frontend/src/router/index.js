import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/store/user'

const routes = [
    {
        path: '/login',
        name: 'Login',
        component: () => import('@/views/Login.vue'),
        meta: { requiresAuth: false }
    },
    {
        path: '/register',
        name: 'Register',
        component: () => import('@/views/Register.vue'),
        meta: { requiresAuth: false }
    },
    {
        path: '/',
        component: () => import('@/layouts/MainLayout.vue'),
        meta: { requiresAuth: true },
        children: [
            {
                path: '',
                name: 'Dashboard',
                component: () => import('@/views/Dashboard.vue')
            },
            {
                path: 'words',
                name: 'Words',
                component: () => import('@/views/words/WordList.vue')
            },
            {
                path: 'words/learn',
                name: 'LearnWords',
                component: () => import('@/views/words/Learn.vue')
            },
            {
                path: 'words/review',
                name: 'ReviewWords',
                component: () => import('@/views/words/Review.vue')
            },
            {
                path: 'review',
                name: 'Review',
                component: () => import('@/views/words/Review.vue')
            },
            {
                path: 'listening',
                name: 'ListeningPractice',
                component: () => import('@/views/english/ListeningPractice.vue')
            },
            {
                path: 'reading',
                name: 'ReadingPractice',
                component: () => import('@/views/english/ReadingPractice.vue')
            },
            {
                path: 'speaking',
                name: 'SpeakingPractice',
                component: () => import('@/views/english/SpeakingPractice.vue')
            },
            {
                path: 'wrong-words',
                name: 'WrongWords',
                component: () => import('@/views/words/WrongWords.vue')
            },
            {
                path: 'notes',
                name: 'Notes',
                component: () => import('@/views/Notes.vue')
            },
            {
                path: 'todo',
                name: 'Todo',
                component: () => import('@/views/Todo.vue')
            },
            {
                path: 'stats',
                name: 'Stats',
                component: () => import('@/views/Stats.vue')
            },
            {
                path: 'ai-advisor',
                name: 'AIAdvisor',
                component: () => import('@/views/AIAdvisor.vue')
            },
            {
                path: 'profile',
                name: 'Profile',
                component: () => import('@/views/Profile.vue')
            },
            {
                path: 'documents',
                name: 'DocumentAssistant',
                component: () => import('@/views/document/DocumentAssistant.vue')
            },
            // 编程学习路由
            {
                path: 'programming',
                name: 'ProgrammingHome',
                component: () => import('@/views/programming/ProgrammingHome.vue')
            },
            {
                path: 'programming/playground',
                name: 'CodePlayground',
                component: () => import('@/views/programming/CodePlayground.vue')
            },
            {
                path: 'programming/:language',
                name: 'LanguageCourses',
                component: () => import('@/views/programming/LanguageCourses.vue')
            },
            {
                path: 'programming/:language/course/:courseId',
                name: 'CourseLessons',
                component: () => import('@/views/programming/CourseLessons.vue')
            },
            // 学习间歇室路由
            {
                path: 'games',
                name: 'GameCenter',
                component: () => import('@/views/GameCenter.vue')
            },
            {
                path: 'games/memory-cards',
                name: 'MemoryCards',
                component: () => import('@/views/games/MemoryCards.vue')
            },
            {
                path: 'games/schulte-grid',
                name: 'SchulteGrid',
                component: () => import('@/views/games/SchulteGrid.vue')
            },
            {
                path: 'games/game-2048',
                name: 'Game2048',
                component: () => import('@/views/games/Game2048.vue')
            },
            {
                path: 'games/color-fill',
                name: 'ColorFill',
                component: () => import('@/views/games/ColorFill.vue')
            },
            {
                path: 'games/number-sequence',
                name: 'NumberSequence',
                component: () => import('@/views/games/NumberSequence.vue')
            },
            {
                path: 'games/sudoku',
                name: 'SimpleSudoku',
                component: () => import('@/views/games/SimpleSudoku.vue')
            },
            {
                path: 'games/spot-difference',
                name: 'SpotDifference',
                component: () => import('@/views/games/SpotDifference.vue')
            },
            {
                path: 'games/sokoban',
                name: 'Sokoban',
                component: () => import('@/views/games/Sokoban.vue')
            },
            {
                path: 'games/parkour',
                name: 'Parkour',
                component: () => import('@/views/games/Parkour.vue')
            },
            {
                path: 'games/leaderboard',
                name: 'GameLeaderboard',
                component: () => import('@/views/games/Leaderboard.vue')
            },
            {
                path: 'games/history',
                name: 'GameHistory',
                component: () => import('@/views/games/GameHistory.vue')
            },
            // 社区路由
            {
                path: 'community',
                name: 'Community',
                component: () => import('@/views/Community.vue')
            },
            {
                path: 'community/:id',
                name: 'CommunityDetail',
                component: () => import('@/views/CommunityDetail.vue')
            },
            {
                path: 'community/user/:id',
                name: 'UserProfile',
                component: () => import('@/views/UserProfile.vue')
            }
        ]
    },
    // 管理员路由
    {
        path: '/admin',
        component: () => import('@/layouts/AdminLayout.vue'),
        meta: { requiresAuth: true, requiresAdmin: true },
        children: [
            {
                path: '',
                name: 'AdminDashboard',
                component: () => import('@/views/admin/Dashboard.vue')
            },
            {
                path: 'users',
                name: 'AdminUsers',
                component: () => import('@/views/admin/Users.vue')
            },
            {
                path: 'words',
                name: 'AdminWords',
                component: () => import('@/views/admin/Words.vue')
            },
            {
                path: 'listening',
                name: 'AdminListening',
                component: () => import('@/views/admin/ListeningManage.vue')
            },
            {
                path: 'reading',
                name: 'AdminReading',
                component: () => import('@/views/admin/ReadingManage.vue')
            },
            {
                path: 'speaking',
                name: 'AdminSpeaking',
                component: () => import('@/views/admin/SpeakingManage.vue')
            },
            {
                path: 'games',
                name: 'AdminGames',
                component: () => import('@/views/admin/Games.vue')
            },
            {
                path: 'notes',
                name: 'AdminNotes',
                component: () => import('@/views/admin/Notes.vue')
            },
            {
                path: 'settings',
                name: 'AdminSettings',
                component: () => import('@/views/admin/Settings.vue')
            },
            {
                path: 'programming',
                name: 'AdminProgramming',
                component: () => import('@/views/admin/ProgrammingManage.vue')
            },
            {
                path: 'community',
                name: 'AdminCommunity',
                component: () => import('@/views/admin/CommunityManage.vue')
            }
        ]
    }
]

const router = createRouter({
    history: createWebHistory(),
    routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
    const userStore = useUserStore()

    if (to.meta.requiresAuth && !userStore.isLoggedIn) {
        next('/login')
    } else if ((to.path === '/login' || to.path === '/register') && userStore.isLoggedIn) {
        next('/')
    } else if (to.meta.requiresAdmin && !userStore.userInfo?.is_admin) {
        // 需要管理员权限但用户不是管理员
        next('/')
    } else {
        next()
    }
})

export default router
