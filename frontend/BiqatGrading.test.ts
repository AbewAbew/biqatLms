import { expect, it, vi } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import Grading from '@/pages/BiqatGrading.vue'

const { call, error } = vi.hoisted(() => ({ call: vi.fn(), error: vi.fn() }))
vi.mock('vue-router', () => ({
  useRoute: () => ({ query: { course: 'arbitration' } }),
}))
vi.mock('@/utils', () => ({
  sanitizeHTML: (v: string) => v,
  cleanError: (v: string) => v,
}))
vi.mock('@/components/Layouts/LayoutHeader.vue', () => ({
  default: { template: '<header><slot name="left-header"/></header>' },
}))
vi.mock('frappe-ui', () => ({
  call,
  toast: { error, success: vi.fn() },
  Button: { template: '<button><slot/></button>' },
  Checkbox: { template: '<input type="checkbox" />' },
  TabButtons: { template: '<div />' },
  Badge: { template: '<span><slot/></span>' },
  FormControl: {
    props: ['modelValue'],
    template:
      '<input :value="modelValue" @input="$emit(\'update:modelValue\', $event.target.value)"/>',
  },
}))

it('opens the selected course and requires an explicit mark including zero', async () => {
  const translate = (s: string) => s
  vi.stubGlobal('__', translate)
  const row = {
    id: 'q1',
    kind: 'quiz',
    remaining: 1,
    learner: 'Test learner',
    title: 'Quiz one',
    submitted: '2026-12-27',
    answers: [
      { id: 'q1', marks: null, marks_out_of: 5, answer: 'Test answer' },
    ],
  }
  call
    .mockResolvedValueOnce({ kind: 'instructor' })
    .mockResolvedValueOnce({ courses: [] })
    .mockResolvedValueOnce({ rows: [row] })
  const wrapper = mount(Grading, { global: { mocks: { __: translate } } })
  await flushPromises()
  expect(call.mock.calls[2][1].course).toBe('arbitration')
  await wrapper.get('main button.text-left').trigger('click')
  expect(wrapper.text()).toContain('Test answer')
  const save = wrapper.get('article button')
  await save.trigger('click')
  expect(error).toHaveBeenCalledTimes(1)
  call.mockResolvedValueOnce({}).mockResolvedValueOnce({ rows: [] })
  await wrapper.get('article input[type=number]').setValue('0')
  await save.trigger('click')
  await flushPromises()
  expect(call.mock.calls[3][1]).toMatchObject({ quiz_result: 'q1', marks: 0 })
  wrapper.unmount()
  vi.unstubAllGlobals()
})

it('clears the course filter and can move from an empty queue to graded work', async () => {
  const translate = (s: string) => s
  vi.stubGlobal('__', translate)
  call.mockReset()
    .mockResolvedValueOnce({ kind: 'instructor' })
    .mockResolvedValueOnce({ courses: [{ name: 'arbitration', title: 'Arbitration' }] })
    .mockResolvedValue({ rows: [] })
  const wrapper = mount(Grading, { global: { mocks: { __: translate } } })
  await flushPromises()
  expect(wrapper.text()).toContain('No matching submissions')
  await wrapper.get('main button').trigger('click')
  await flushPromises()
  expect(call.mock.calls.at(-1)?.[1].course).toBe('')
  expect(wrapper.text()).toContain('No pending submissions')
  await wrapper.get('main button').trigger('click')
  await flushPromises()
  expect(call.mock.calls.at(-1)?.[1].status).toBe('graded')
  expect(wrapper.text()).toContain('No graded submissions yet')
  wrapper.unmount()
  vi.unstubAllGlobals()
})
