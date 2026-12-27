import { afterEach, expect, it, vi } from 'vitest'
import { flushPromises, mount } from '@vue/test-utils'
import ListView from '../../node_modules/frappe-ui/src/components/ListView/ListView.vue'
import Finance from '@/pages/Home/FinancePayments.vue'

const { call } = vi.hoisted(() => ({ call: vi.fn() }))
vi.mock('@/utils', () => ({ cleanError: (s: string) => s }))
vi.mock('frappe-ui', () => ({
	get ListView() { return ListView },
	call,
	toast: { success: vi.fn(), error: vi.fn() },
	Badge: { template: '<span><slot/></span>' },
	Button: { template: '<button><slot/></button>' },
	TabButtons: { template: '<div />' },
	Checkbox: {
		template: `<input type="checkbox" @change="$emit('update:modelValue', $event.target.checked)" />`,
	},
	FormControl: { template: `<input @input="$emit('update:modelValue', $event.target.value)" />` },
	Dialog: {
		props: ['open'],
		template: '<aside v-if="open"><slot/><slot name="actions"/></aside>',
	},
}))
const report = {
	courses: [],
	total: 1,
	pending: 0,
	issues: 1,
	unreconciled: 1,
	amounts: [{ amount: 4000, currency: 'ETB' }],
	rows: [
		{
			name: 'P1',
			member: 'student@example.org',
			student: 'Test Student',
			payment_received: 1,
			creation: '2026-08-17 12:58:33',
			title: 'Arbitration',
			enrolled: false,
			amount: 4000,
			currency: 'ETB',
			payment_id: 'reference-123',
		},
	],
}

function render(initial = report) {
	const translate = (s: string) => s
	vi.stubGlobal('__', translate)
	return mount(Finance, { props: { initial }, global: { mocks: { __: translate } } })
}

afterEach(() => {
	vi.unstubAllGlobals()
	vi.useRealTimers()
	call.mockReset()
})

it('shows distinct statuses and requires confirmation before reconciliation', async () => {
	const wrapper = render()
	expect(wrapper.text()).toContain('ETB 4,000')
	expect(wrapper.text()).toContain('Not enrolled')
	expect(wrapper.text()).toContain('17 Aug 2026')
	await wrapper.get('button[class*="unset"]').trigger('click')
	expect(wrapper.get('aside').text()).toContain('reference-123')
	const action = wrapper.findAll('aside button')[1]
	expect(action.attributes('disabled')).toBeDefined()
	await wrapper.get('aside input').setValue(true)
	call.mockResolvedValueOnce(null).mockResolvedValueOnce(report)
	await action.trigger('click')
	await flushPromises()
	expect(call).toHaveBeenNthCalledWith(1, 'biqat_lms.workspaces.reconcile', { payment: 'P1' })
	expect(wrapper.find('aside').exists()).toBe(false)
	wrapper.unmount()
})

it('searches the full ledger and shows the filtered empty state', async () => {
	vi.useFakeTimers()
	const wrapper = render()
	call.mockResolvedValueOnce({ ...report, total: 0, amounts: [], rows: [] })
	await wrapper.get('input').setValue('missing')
	await vi.advanceTimersByTimeAsync(300)
	expect(call).toHaveBeenCalledWith(
		'biqat_lms.workspaces.payments',
		expect.objectContaining({ start: 0, search: 'missing' }),
	)
	expect(wrapper.text()).toContain('No matching payments.')
	wrapper.unmount()
})
