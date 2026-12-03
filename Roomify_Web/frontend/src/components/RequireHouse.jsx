import { Outlet } from 'react-router'
import { useUser } from '../api/userContext.js'

function RequireHouse() {
  const { user } = useUser()

  if (user && user.role === 'tenant' && !user.house_id) {
    return (
      <div className="waiting-page">
        {/* The Roomify logo shape, drawn bigger: a short and a tall block with the green window */}
        <svg className="waiting-house" width="96" height="80" viewBox="0 0 96 80" aria-hidden="true">
          <rect x="14" y="30" width="30" height="46" rx="5" />
          <rect x="50" y="8" width="32" height="68" rx="5" />
          <rect className="waiting-window" x="58" y="44" width="14" height="16" rx="2" />
        </svg>

        <h1>Waiting for assignment</h1>
        <p className="waiting-text">Wait for your property manager to add you to your house.</p>

        <p className="waiting-label">You registered with</p>
        <p className="waiting-email">{user.email}</p>


        <div className="waiting-steps">
          <span className="waiting-step"><span className="step-dot done" />Account created</span>
          <span className="waiting-line" />
          <span className="waiting-step"><span className="step-dot" />Added to a house</span>
        </div>
      </div>
    )
  }

  return <Outlet />
}

export default RequireHouse
