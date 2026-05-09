import { useNavigate } from 'react-router-dom';
import KmitLoginForm from '@/components/ui/forensic-login-form';

export default function LoginPage() {
  const navigate = useNavigate();

  return (
    <KmitLoginForm
      onLogin={() => navigate('/home')}
      onSignupClick={() => navigate('/signup')}
      onBackClick={() => navigate('/')}
    />
  );
}
