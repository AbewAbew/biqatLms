<template>
	<section class="space-y-5 text-base text-ink-gray-9">
		<div class="grid grid-cols-2 gap-3 lg:grid-cols-4">
			<div
				v-for="metric in metrics"
				:key="metric.label"
				class="rounded-lg border bg-surface-elevation-1 p-4"
			>
				<div class="mb-2 text-sm text-ink-gray-7">{{ metric.label }}</div>
				<div
					v-for="value in metric.values"
					:key="value"
					class="break-words text-xl font-semibold tabular-nums"
					:class="metric.color"
				>
					{{ value }}
				</div>
			</div>
		</div>
		<div class="flex flex-wrap items-center justify-between gap-3">
			<div class="flex items-center gap-2">
				<span class="text-lg-semibold">{{ __('Payments') }}</span>
				<Badge>{{ report.total }}</Badge>
			</div>
			<TabButtons v-model="filters.state" :options="states" />
		</div>
		<div class="grid grid-cols-2 items-end gap-3 lg:grid-cols-[2fr_1.5fr_1fr_1fr_auto]">
			<FormControl
				v-model="filters.search"
				class="col-span-2 lg:col-span-1"
				type="text"
				:label="__('Search')"
				:placeholder="__('Name, email or reference')"
			>
				<template #prefix><span class="lucide-search size-4 text-ink-gray-5" /></template>
			</FormControl>
			<FormControl
				v-model="filters.course"
				class="col-span-2 min-w-0 lg:col-span-1"
				type="select"
				:label="__('Course')"
				:options="courseOptions"
			/>
			<FormControl
				v-model="filters.from_date"
				type="date"
				:label="__('From')"
				:placeholder="__('Start date')"
			/>
			<FormControl
				v-model="filters.to_date"
				type="date"
				:label="__('To')"
				:placeholder="__('End date')"
			/>
			<Button variant="ghost" :disabled="!filtered" @click="reset">{{
				__('Clear filters')
			}}</Button>
		</div>
		<div v-if="error" role="alert" class="flex items-center gap-3 text-ink-red-4">
			{{ error }} <Button @click="load(0)">{{ __('Retry') }}</Button>
		</div>
		<div v-else-if="loading" role="status" class="py-8 text-center text-ink-gray-6">
			{{ __('Loading payments…') }}
		</div>
		<div
			v-else-if="!report.rows.length"
			class="rounded-lg border py-12 text-center text-ink-gray-7"
		>
			{{
				filtered ? __('No matching payments.') : __('No payments have been recorded yet.')
			}}
		</div>
		<template v-else>
			<ListView
				:columns="columns"
				:rows="report.rows"
				row-key="name"
				:options="{ selectable: false, rowHeight: 64, onRowClick: openPayment }"
			>
				<template #cell="{ column, row }">
					<div v-if="column.key === 'student'" class="space-y-1">
						<div class="truncate font-medium">{{ row.student || row.member }}</div>
						<div v-if="row.student" class="truncate text-sm text-ink-gray-6">
							{{ row.member }}
						</div>
					</div>
					<div v-else-if="column.key === 'title'" class="truncate" :title="row.title">
						{{ row.title || row.payment_for_document }}
						<div v-if="purpose(row)" class="mt-1 text-sm text-ink-gray-6">
							{{ purpose(row) }}
						</div>
					</div>
					<div
						v-else-if="column.key === 'amount'"
						class="truncate font-medium tabular-nums"
					>
						{{ money(row) }}
					</div>
					<span v-else-if="column.key === 'creation'">{{ date(row.creation) }}</span>
					<Badge v-else :theme="badge(row, column.key).theme">{{
						badge(row, column.key).label
					}}</Badge>
				</template>
			</ListView>
			<div
				class="flex flex-wrap items-center justify-between gap-2 text-sm text-ink-gray-6"
			>
				<span>{{ start + 1 }}–{{ start + report.rows.length }} / {{ report.total }}</span>
				<div v-if="report.total > 20" class="flex gap-2">
					<Button :disabled="!start" @click="load(start - 20)">{{
						__('Previous')
					}}</Button>
					<Button
						:disabled="start + report.rows.length >= report.total"
						@click="load(start + 20)"
						>{{ __('Next') }}</Button
					>
				</div>
			</div>
		</template>
		<Dialog v-model:open="show" :title="__('Payment details')" size="lg">
			<template v-if="payment">
				<div class="mb-4 text-xl font-semibold">{{ money(payment) }}</div>
				<dl class="space-y-3 text-base">
					<div
						v-for="[label, value] in details"
						:key="label"
						class="grid grid-cols-5 gap-2"
					>
						<dt class="col-span-2 text-ink-gray-6">{{ label }}</dt>
						<dd class="col-span-3 break-words">{{ value || __('Not recorded') }}</dd>
					</div>
				</dl>
				<div v-if="canCheck" class="mt-5 border-t pt-4">
					<Checkbox
						v-model="confirmed"
						:label="__('I matched this payment against the settlement record.')"
					/>
					<div class="mt-2 text-sm text-ink-gray-6">
						{{
							__(
								'Reconciliation records your check and leaves enrollment unchanged.',
							)
						}}
					</div>
				</div>
			</template>
			<template #actions>
				<div class="flex justify-end gap-2">
					<Button @click="show = false">{{ __('Close') }}</Button>
					<Button
						v-if="canCheck"
						variant="solid"
						:disabled="!confirmed || saving"
						:loading="saving"
						@click="reconcile"
						>{{ __('Mark reconciled') }}</Button
					>
				</div>
			</template>
		</Dialog>
	</section>
</template>

<script setup>
import { computed, onBeforeUnmount, reactive, ref, watch } from 'vue'
import {
	Badge,
	Button,
	Checkbox,
	Dialog,
	FormControl,
	ListView,
	TabButtons,
	call,
	toast,
} from 'frappe-ui'
import { cleanError } from '@/utils'

const props = defineProps({ initial: { type: Object, required: true } })
const report = ref(props.initial)
const start = ref(0)
const loading = ref(false)
const error = ref('')
const payment = ref(null)
const show = ref(false)
const confirmed = ref(false)
const saving = ref(false)
const defaults = { state: 'all', search: '', course: '', from_date: '', to_date: '' }
const filters = reactive({ ...defaults })
const filtered = computed(() =>
	Object.keys(defaults).some((key) => (filters[key] || '') !== defaults[key]),
)
const reset = () => Object.assign(filters, defaults)
const states = [
	{ label: __('All'), value: 'all' },
	{ label: __('Received'), value: 'received' },
	{ label: __('Pending'), value: 'pending' },
]
const courseOptions = [{ label: __('All courses'), value: '' }, ...props.initial.courses]
const columns = [
	{ label: __('Student'), key: 'student', width: 'minmax(175px, 2fr)' },
	{ label: __('Course / batch'), key: 'title', width: 'minmax(160px, 2fr)' },
	{ label: __('Amount'), key: 'amount', width: 'minmax(120px, 1fr)' },
	{ label: __('Payment'), key: 'received', width: '100px' },
	{ label: __('Reconciliation'), key: 'checked', width: '125px' },
	{ label: __('Enrollment'), key: 'enrolled', width: '110px' },
	{ label: __('Date'), key: 'creation', width: '100px' },
]
const money = (row) =>
	[row.currency, Number(row.amount).toLocaleString('en-US', { maximumFractionDigits: 6 })]
		.filter(Boolean)
		.join(' ')
const date = (value) =>
	value
		? new Date(value.slice(0, 10) + 'T12:00:00').toLocaleDateString('en-GB', {
				day: 'numeric',
				month: 'short',
				year: 'numeric',
			})
		: ''
const purpose = (row) =>
	row.payment_for_certificate
		? __('Certificate')
		: row.payment_for_document_type === 'LMS Batch'
			? __('Batch')
			: ''
const metrics = computed(() => [
	{
		label: __('Total received'),
		values: report.value.amounts.length ? report.value.amounts.map(money) : ['0'],
	},
	{ label: __('Pending payments'), values: [report.value.pending] },
	{
		label: __('Unreconciled'),
		values: [report.value.unreconciled],
		color: report.value.unreconciled ? 'text-ink-amber-3' : '',
	},
	{
		label: __('Enrollment issues'),
		values: [report.value.issues],
		color: report.value.issues ? 'text-ink-red-4' : '',
	},
])
function badge(row, key) {
	const none = { label: '—', theme: 'gray' }
	if (key === 'received')
		return row.payment_received
			? { label: __('Received'), theme: 'green' }
			: { label: __('Pending'), theme: 'orange' }
	if (key === 'checked')
		return row.biqat_checked_by
			? { label: __('Reconciled'), theme: 'green' }
			: row.payment_received
				? { label: __('Unreconciled'), theme: 'orange' }
				: none
	if (row.enrolled == null) return none
	if (row.enrolled) return { label: __('Enrolled'), theme: 'green' }
	return row.payment_received ? { label: __('Not enrolled'), theme: 'red' } : none
}
const canCheck = computed(
	() =>
		payment.value?.payment_received && !payment.value.own && !payment.value.biqat_checked_by,
)
const details = computed(() => {
	const row = payment.value
	if (!row) return []
	return [
		[__('Student'), row.student || row.member],
		[__('Email'), row.member],
		[__('Course / batch'), row.title || row.payment_for_document],
		[__('Created'), date(row.creation)],
		[__('Payment record'), row.name],
		[__('Transaction reference'), row.payment_id],
		[__('Order reference'), row.order_id],
		[__('Payment source'), row.source],
		[__('Payment method'), row.payment_method],
		[__('Payment'), badge(row, 'received').label],
		[__('Enrollment'), badge(row, 'enrolled').label],
		[__('Reconciliation'), badge(row, 'checked').label],
		...(row.biqat_checked_by
			? [
					[__('Checked by'), row.biqat_checked_by],
					[__('Checked on'), row.biqat_checked_on?.slice(0, 16)],
				]
			: []),
	]
})
function openPayment(row) {
	payment.value = row
	confirmed.value = false
	show.value = true
}
const message = (e) => cleanError(e.messages?.[0] || e.message || __('Unable to load payments.'))
let timer,
	sequence = 0
watch(filters, () => {
	clearTimeout(timer)
	sequence++
	loading.value = true
	timer = setTimeout(() => load(0), 250)
})
onBeforeUnmount(() => {
	clearTimeout(timer)
	sequence++
})
async function load(offset) {
	const id = ++sequence
	loading.value = true
	error.value = ''
	try {
		const result = await call('biqat_lms.workspaces.payments', {
			...filters,
			from_date: filters.from_date || '',
			to_date: filters.to_date || '',
			start: offset,
		})
		if (id !== sequence) return
		report.value = result
		start.value = offset
	} catch (e) {
		if (id === sequence) error.value = message(e)
	} finally {
		if (id === sequence) loading.value = false
	}
}
async function reconcile() {
	if (!confirmed.value || !canCheck.value || saving.value) return
	saving.value = true
	try {
		await call('biqat_lms.workspaces.reconcile', { payment: payment.value.name })
		show.value = false
		toast.success(__('Payment reconciled'))
		await load(start.value)
	} catch (e) {
		toast.error(message(e))
	} finally {
		saving.value = false
	}
}
</script>
