import { expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import Graders from '@/pages/Courses/CourseGraders.vue'
import Home from '@/pages/Home/Home.vue'
import Detail from '@/pages/Courses/CourseDetail.vue'

const { call, submit, dialog } = vi.hoisted(() => ({ call: vi.fn(), submit: vi.fn(), dialog: vi.fn() }))
vi.mock('@/utils', () => ({ cleanError: (value: string) => value }))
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
	usePageMeta: vi.fn(), LoadingIndicator: {}, call, toast: { success: vi.fn() },
	MultiSelect: { template: `<button @click="$emit('update:modelValue', ['grader@example.org'])">Choose grader</button>` },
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

it('assigns a staff account to an existing course only on explicit save', async () => {
	const result = { selected: [], options: [], restricted: [] }
	call.mockResolvedValueOnce(result).mockResolvedValueOnce({ ...result, selected: ['grader@example.org'] })
	const wrapper = mount(Graders, { props: { course: 'tax-101' }, global: options(true) })
	await flushPromises()
	await wrapper.get('button').trigger('click')
	expect(call).toHaveBeenCalledTimes(1)
	expect(wrapper.text()).toContain('Save grading access')
	await wrapper.findAll('button')[1].trigger('click')
	await flushPromises()
	expect(call).toHaveBeenLastCalledWith('biqat_lms.teaching.save_course_graders', {
		course: 'tax-101', teachers: ['grader@example.org'], previous: [],
	})
	expect(wrapper.text()).not.toContain('Save grading access')
})
