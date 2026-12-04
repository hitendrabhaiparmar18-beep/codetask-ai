import React, { useState } from 'react';
import { supabase } from './supabase';
import { Sparkles, Mail, Lock, User, Eye, EyeOff } from 'lucide-react';

export default function AuthPage() {
  const [mode, setMode] = useState('login');
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  async function handleSubmit(e) {
    e.preventDefault();
    setBusy(true);
    setMessage('');
    setError('');

    try {
      if (mode === 'register') {
        if (password.length < 6) {
          throw new Error('Password must be at least 6 characters.');
        }

        const { data, error } = await supabase.auth.signUp({
          email,
          password,
          options: {
            data: { full_name: name },
            emailRedirectTo: window.location.origin
          }
        });

        if (error) throw error;

        if (!data.session) {
          setMessage('Registration successful! Please check your email and confirm your account.');
        } else {
          setMessage('Account created successfully!');
        }
      } else {
        const { error } = await supabase.auth.signInWithPassword({
          email,
          password
        });

        if (error) throw error;
      }
    } catch (err) {
      setError(err.message || 'Something went wrong.');
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card">
        <div className="auth-logo">
          <span><Sparkles size={24} /></span>
          <div><b>CodeTask<span>AI</span></b><small>CODING TASK FACTORY</small></div>
        </div>

        <div className="auth-heading">
          <small className="eyebrow">WELCOME TO CODETASK AI</small>
          <h1>{mode === 'login' ? 'Welcome back' : 'Create your account'}</h1>
          <p>{mode === 'login' ? 'Sign in to access your coding task workspace.' : 'Create an account to start generating better coding tasks.'}</p>
        </div>

        <div className="auth-tabs">
          <button type="button" className={mode === 'login' ? 'selected' : ''} onClick={() => {setMode('login');setMessage('');setError('');}}>Login</button>
          <button type="button" className={mode === 'register' ? 'selected' : ''} onClick={() => {setMode('register');setMessage('');setError('');}}>Register</button>
        </div>

        <form onSubmit={handleSubmit}>
          {mode === 'register' && <>
            <label className="auth-label">Full Name</label>
            <div className="auth-input"><User size={17}/><input value={name} onChange={e=>setName(e.target.value)} placeholder="Enter your full name" required /></div>
          </>}

          <label className="auth-label">Email Address</label>
          <div className="auth-input"><Mail size={17}/><input type="email" value={email} onChange={e=>setEmail(e.target.value)} placeholder="you@example.com" required /></div>

          <label className="auth-label">Password</label>
          <div className="auth-input">
            <Lock size={17}/>
            <input type={showPassword ? 'text' : 'password'} value={password} onChange={e=>setPassword(e.target.value)} placeholder="Enter your password" minLength={6} required />
            <button type="button" className="password-toggle" onClick={()=>setShowPassword(!showPassword)}>{showPassword ? <EyeOff size={17}/> : <Eye size={17}/>}</button>
          </div>

          {error && <div className="auth-error">{error}</div>}
          {message && <div className="auth-success">{message}</div>}

          <button className="primary auth-submit" disabled={busy}>{busy ? 'Please wait...' : mode === 'login' ? 'Sign In' : 'Create Account'}</button>
        </form>

        <p className="auth-footer">Secure authentication powered by Supabase</p>
      </div>
    </div>
  );
}
