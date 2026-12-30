import { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import axios from 'axios';
import ThemeToggle from '@/components/ThemeToggle';
import { ArrowLeft, Calendar, Plus } from 'lucide-react';
import { Button } from '@/components/ui/button';

// Modular Components
import JobCreationForm from '@/components/Jobs/JobCreationForm';
import JobList from '@/components/Jobs/JobList';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ScheduledJobsPage = () => {
  const navigate = useNavigate();
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [creating, setCreating] = useState(false);
  
  // Form state
  const [name, setName] = useState('');
  const [urls, setUrls] = useState('');
  const [schedule, setSchedule] = useState('daily');
  const [time, setTime] = useState('09:00');

  const fetchJobs = useCallback(async () => {
    try {
      setLoading(true);
      const { data } = await axios.get(`${API}/scheduled-jobs`, { withCredentials: true });
      setJobs(data);
    } catch (error) {
      console.error('Failed to fetch jobs:', error);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchJobs();
  }, [fetchJobs]);

  const createJob = async () => {
    try {
      setCreating(true);
      const urlList = urls.split('\n').filter(u => u.trim());
      
      await axios.post(
        `${API}/scheduled-jobs`,
        { name, urls: urlList, schedule, time },
        { withCredentials: true }
      );
      
      setShowCreateForm(false);
      setName('');
      setUrls('');
      setSchedule('daily');
      setTime('09:00');
      fetchJobs();
    } catch (error) {
      console.error('Failed to create job:', error);
    } finally {
      setCreating(false);
    }
  };

  const deleteJob = async (jobId) => {
    try {
      await axios.delete(`${API}/scheduled-jobs/${jobId}`, { withCredentials: true });
      fetchJobs();
    } catch (error) {
      console.error('Failed to delete job:', error);
    }
  };

  return (
    <div className="min-h-screen bg-background">
      <motion.header
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="border-b border-border bg-background/90 backdrop-blur-md sticky top-0 z-50"
      >
        <div className="w-full max-w-[1440px] mx-auto px-4 md:px-8 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <Button onClick={() => navigate('/')} variant="ghost" className="hover:bg-muted">
                <ArrowLeft className="w-5 h-5" strokeWidth={1.5} />
              </Button>
              <div className="flex items-center space-x-3">
                <div className="w-10 h-10 bg-[#002FA7] rounded-sm flex items-center justify-center">
                  <Calendar className="w-6 h-6 text-white" strokeWidth={2} />
                </div>
                <h1 className="text-2xl font-bold text-foreground" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>
                  Scheduled Jobs
                </h1>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <ThemeToggle />
              <Button
                onClick={() => setShowCreateForm(!showCreateForm)}
                className="bg-[#002FA7] hover:bg-[#001F75] text-white"
              >
                <Plus className="w-5 h-5 mr-2" />
                {showCreateForm ? 'Cancel' : 'New Job'}
              </Button>
            </div>
          </div>
        </div>
      </motion.header>

      <div className="w-full max-w-[1440px] mx-auto px-4 md:px-8 py-8">
        {showCreateForm && (
          <JobCreationForm 
            name={name} setName={setName}
            urls={urls} setUrls={setUrls}
            schedule={schedule} setSchedule={setSchedule}
            time={time} setTime={setTime}
            creating={creating} createJob={createJob}
          />
        )}

        <JobList jobs={jobs} loading={loading} deleteJob={deleteJob} />
      </div>
    </div>
  );
};

export default ScheduledJobsPage;
