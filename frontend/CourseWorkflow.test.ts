import { expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import ListView from '../../node_modules/frappe-ui/src/components/ListView/ListView.vue'
import Graders from '@/pages/Courses/CourseGraders.vue'
import Home from '@/pages/Home/Home.vue'
import Detail from '@/pages/Courses/CourseDetail.vue'

const { call, submit, dialog } = vi.hoisted(() => ({ call: vi.fn(), submit: vi.fn(), dialog: vi.fn() }))
vi.mock('@/utils', () => ({ cleanError: (value: string) => value }))
vi.mock('@/stores/session', () => ({ sessionStore: () => ({ brand: {} }) }))
const push = vi.hoisted(() => vi.fn())
vi.mock('@/components/CourseCard.vue', () => ({
	default: { props: ['course'], template: '<div>{{ course.title }}</div>' },
}))
vi.mock('vue-router', () => ({
	RouterLink: { template: '<a><slot /></a>' },
	useRoute: () => ({ name: 'Home', query: {}, hash: '' }),
	useRouter: () => ({ push, replace: vi.fn() }),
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
	get ListView() { return ListView },
	Dialog: { props: ['open'], template: '<aside v-if="open"><slot/><slot name="actions"/></aside>' },
	createResource: ({ url }: {url: string}) => ({
		data: url.endsWith('get_course_details')
			? { name: 'legacy-draft', published: 0, instructors: [{ name: 'teacher' }] }
			: [],
		submit,
	}),
	usePageMeta: vi.fn(), LoadingIndicator: {}, call, toast: { success: vi.fn() },
	MultiSelect: { template: `<button @click="$emit('update:modelValue', ['grader@example.org'])">Choose grader</button>` },
	Button: { template: '<button><slot /></button>' },
	Tabs: { template: '<div />' }, Badge: { template: "<span><slot /></span>" }, Breadcrumbs: {}, Dropdown: {}, Tooltip: {},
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

it('shows student cards with only permitted teaching actions and clears them on workspace change', async () => {
	const home = mount(Home, { global: options() })
	const target = document.createElement('div')
	const review = vi.fn()
	const courses = [
		{ name: 'tax', title: 'Tax Law', published: 1, pending: 0 },
		{ name: 'draft', title: 'Draft', editor: true, pending: 2 },
		{ name: 'review', title: 'Submitted', editor: true, status: 'Under Review' },
	]
	window.dispatchEvent(new CustomEvent('biqat-teaching-courses', { detail: { target, courses, review } }))
	await flushPromises()
	const cards = target.querySelectorAll('article')
	expect(cards).toHaveLength(3)
	expect(cards[0].textContent).toContain('Tax Law')
	expect(cards[0].textContent).toContain('Grading (0)')
	expect(cards[0].textContent).toContain('Open course')
	expect(cards[0].textContent).not.toContain('Manage course')
	cards[0].querySelector('button')!.click()
	expect(push).toHaveBeenCalledWith({ name: 'Grading', query: { course: 'tax' } })
	expect(cards[1].textContent).toContain('Manage course')
	cards[1].querySelectorAll('button')[2].click()
	expect(review).toHaveBeenCalledWith(courses[1])
	expect(cards[2].textContent).not.toContain('Submit for review')
	window.dispatchEvent(new CustomEvent('biqat-teaching-courses', { detail: null }))
	await flushPromises()
	expect(target.textContent).toBe('')
	home.unmount()
})

it('shows academic summaries and asks before publication without offering grading', async () => {
	const home = mount(Home, { global: options() })
	const target = document.createElement('div')
	const review = vi.fn()
	const course = { name: 'tax', title: 'Tax law', instructors: ['Dr. Hana'], submitted_at: '2026-12-26 23:59:00' }
	const data = {
		options: ['Academic'], published_courses: 12, batches: 1, pending: 2,
		reviews: [course, { name: "legacy", title: "Older course" }],
		outstanding: [{ title: 'Arbitration', teachers: ['Teacher One'], count: 2, oldest: '2026-12-22 12:00:00' }],
	}
	window.dispatchEvent(new CustomEvent('biqat-academic', { detail: { target, data, review } }))
	await flushPromises()
	expect(target.textContent).toContain('Dr. Hana')
	expect(target.textContent).toContain('26 Dec 2026')
	expect(target.textContent).toContain('Submission date unavailable')
	expect(target.textContent).toContain('Teacher One')
	expect(target.textContent).toContain('22 Dec 2026')
	const buttons = () => Array.from(target.querySelectorAll('button'))
	const click = (label: string) => buttons().find(b => b.textContent === label)!.click()
	expect(buttons().some(b => b.textContent === 'Grading')).toBe(false)
	click('Approve and publish')
	await flushPromises()
	expect(review).not.toHaveBeenCalled()
	click('Publish')
	await flushPromises()
	expect(review).toHaveBeenCalledWith(course, 'publish')
	click('Return to instructor')
	await flushPromises()
	expect(review).toHaveBeenCalledWith(course, 'return')
	home.unmount()
})
