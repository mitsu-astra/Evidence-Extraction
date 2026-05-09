import { useNavigate } from 'react-router-dom';
import KmitSignupForm from '@/components/ui/forensic-signup-form';

export default function SignupPage() {
  const navigate = useNavigate();

  return (
    <KmitSignupForm
      onComplete={() => navigate('/home')}
      onLoginClick={() => navigate('/login')}
      onBackClick={() => navigate('/')}
    />
  );
}
