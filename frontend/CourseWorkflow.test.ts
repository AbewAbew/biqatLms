import { expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import Home from '@/pages/Home/Home.vue'
import Detail from '@/pages/Courses/CourseDetail.vue'

const { submit, dialog } = vi.hoisted(() => ({ submit: vi.fn(), dialog: vi.fn() }))
vi.mock('@/stores/session', () => ({ sessionStore: () => ({ brand: {} }) }))
vi.mock('vue-router', () => ({
	useRoute: () => ({ name: 'Home', query: {}, hash: '' }),
	useRouter: () => ({ push: vi.fn(), replace: vi.fn() }),
}))
vi.mock('@/pages/Home/AdminHome.vue', () => ({ default: { template: '<div />' } }))
vi.mock('@/pages/Home/StudentHome.vue', () => ({ default: { template: '<div />' } }))
vi.mock('@/pages/Home/Streak.vue', () => ({ default: { template: '<div />' } }))
vi.mock('@/pages/Courses/NewCourseModal.vue', () => ({
	__esModule: true,
	default: { template: '<button @click="$emit(\'update:modelValue\', false)">Close draft</button>' },
}))
vi.mock('@/components/Layouts/LayoutHeader.vue', () => ({
	default: { template: '<header><slot name="right-header"/></header>' },
}))
vi.mock('@/components/LessonHelp.vue', () => ({ default: { template: '<div />' } }))
vi.mock('@/components/SkeletonLoader.vue', () => ({ default: {} }))
vi.mock('@/components/ShortcutTooltip.vue', () => ({ default: {} }))
vi.mock('@/pages/Courses/CourseEditor.vue', () => ({ default: {} }))
vi.mock('@/pages/Courses/CourseDashboard.vue', () => ({ default: {} }))
vi.mock('@/pages/Courses/CourseOverview.vue', () => ({ default: {} }))
vi.mock('@/pages/Courses/CourseForm.vue', () => ({ default: {} }))
vi.mock('frappe-ui', () => ({
	createResource: ({ url }: {url: string}) => ({
		data: url.endsWith('get_course_details')
			? { name: 'legacy-draft', published: 0, instructors: [{ name: 'teacher' }] }
			: [],
		submit,
	}),
	usePageMeta: vi.fn(), LoadingIndicator: {}, call: vi.fn(), toast: {},
	Button: { template: '<button><slot /></button>' },
	Tabs: { template: '<div />' }, Badge: {}, Breadcrumbs: {}, Dropdown: {}, Tooltip: {},
}))

const translate = (s: string) => s
vi.stubGlobal('__', translate)
const options = (admin = false) => ({
	provide: { $user: { data: { name: admin ? 'Administrator' : 'teacher', is_instructor: true } } },
	mocks: { __: translate },
	config: { globalProperties: { $dialog: dialog } },
})

it('opens and closes a draft from Teaching without leaving Home', async () => {
	const wrapper = mount(Home, { global: options() })
	window.dispatchEvent(new Event('biqat-new-course'))
	await vi.waitFor(() => expect(wrapper.text()).toContain('Close draft'))
	await wrapper.get('button').trigger('click')
	await flushPromises()
	expect(wrapper.text()).not.toContain('Close draft')
	wrapper.unmount()
})

it('requires administrator confirmation to publish an existing draft', async () => {
	const props = { courseName: 'legacy-draft' }
	const teacher = mount(Detail, { props, global: options() })
	expect(teacher.text()).not.toContain('Publish')
	const admin = mount(Detail, { props, global: options(true) })
	expect(admin.get('button').text()).toBe('Publish')
	await admin.get('button').trigger('click')
	expect(submit).not.toHaveBeenCalled()
	dialog.mock.calls[0][0].actions[0].onClick(vi.fn())
	expect(submit).toHaveBeenCalledOnce()
})
