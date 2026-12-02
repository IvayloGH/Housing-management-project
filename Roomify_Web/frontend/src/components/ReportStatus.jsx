import StatusDot from './StatusDot.jsx'

// The steps of a report, in order: the status in the backend and the word the tenant sees
const steps = [
  { code: 'OPEN', text: 'Sent' },
  { code: 'ASSIGNED', text: 'Scheduled' },
  { code: 'IN_PROGRESS', text: 'In progress' },
  { code: 'RESOLVED', text: 'Fixed' },
]

function statusLine(report) {
  if (report.statusCode === 'OPEN') return <StatusDot color="orange">Waiting for the manager</StatusDot>
  if (report.statusCode === 'RESOLVED') {
    return <StatusDot color="grey">Fixed{report.technician ? ' by ' + report.technician : ''}</StatusDot>
  }
  const text = report.statusCode === 'ASSIGNED' ? 'Scheduled' : 'In progress'
  return <StatusDot color="green">{text}{report.technician ? ' · ' + report.technician : ''}</StatusDot>
}

// The status of a report and how far it is: Sent - Scheduled - In progress - Fixed (tenant pages).
// report: from toReport() in api/convert.js
function ReportStatus({ report }) {
  const current = steps.findIndex((s) => s.code === report.statusCode)
  return (
    <span className="report-status">
      {statusLine(report)}
      <span className="waiting-steps">
        {steps.map((s, index) => (
          <span className="waiting-step" key={s.code} aria-current={index === current ? 'step' : undefined}>
            <span className={index <= current ? 'step-dot done' : 'step-dot'} />
            {s.text}
          </span>
        ))}
      </span>
    </span>
  )
}

export default ReportStatus
