import { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { LogOut, User } from 'lucide-react';
import { client } from '@/lib/api';

const NAV = [
  { to: '/ask', label: 'Ask' },
  { to: '/corpus', label: 'Corpus' },
  { to: '/evaluate', label: 'Evaluation' },
  { to: '/readme', label: 'How to use' },
];

const AppHeader = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const [user, setUser] = useState<{ id: string; name?: string | null } | null>(null);

  useEffect(() => {
    client.auth
      .me()
      .then((response) => {
        if (response?.data) setUser(response.data as { id: string; name?: string | null });
      })
      .catch(() => setUser(null));
  }, []);

  return (
    <header className="border-b-2 border-b-[#C4BDAD] bg-[#FBFAF7]">
      <div className="mx-auto flex max-w-[1200px] flex-wrap items-center gap-x-6 gap-y-2 px-6 py-4 md:px-10">
        <Link to="/" className="flex items-baseline gap-2">
          <span className="font-display text-[21px] font-semibold text-[#16243D]">Curriculum Compass</span>
          <span className="hidden text-[13px] text-[#7C8598] sm:inline">HKU major &amp; minor Q&amp;A</span>
        </Link>

        <nav aria-label="Main" className="flex flex-wrap items-center gap-1">
          {NAV.map((item) => {
            const active = location.pathname === item.to;
            return (
              <Link
                key={item.to}
                to={item.to}
                aria-current={active ? 'page' : undefined}
                className={`min-h-[36px] rounded px-3 py-1.5 text-[14px] transition-colors duration-150 ${
                  active
                    ? 'bg-[#E7EEF7] font-medium text-[#1B3A6B]'
                    : 'text-[#4A5468] hover:bg-[#F4F1EA] hover:text-[#16243D]'
                }`}
              >
                {item.label}
              </Link>
            );
          })}
        </nav>

        <div className="ml-auto flex items-center gap-2">
          {user ? (
            <>
              <span
                className="flex h-9 w-9 items-center justify-center rounded border border-[#C4BDAD] bg-white"
                aria-label="Signed in"
                title="Signed in — your questions are saved to your history"
              >
                <User className="h-4 w-4 text-[#4A5468]" aria-hidden="true" />
              </span>
              <button
                type="button"
                aria-label="Sign out"
                onClick={async () => {
                  await client.auth.logout();
                  setUser(null);
                  navigate('/');
                }}
                className="flex h-9 w-9 items-center justify-center rounded border border-[#C4BDAD] bg-white text-[#4A5468] transition-colors duration-150 hover:bg-[#F4F1EA]"
              >
                <LogOut className="h-4 w-4" aria-hidden="true" />
              </button>
            </>
          ) : (
            <button
              type="button"
              onClick={() => client.auth.toLogin()}
              className="min-h-[36px] rounded border border-[#1B3A6B] px-3 text-[14px] font-medium text-[#1B3A6B] transition-colors duration-150 hover:bg-[#E7EEF7]"
            >
              Sign in to save history
            </button>
          )}
        </div>
      </div>
    </header>
  );
};

export default AppHeader;
