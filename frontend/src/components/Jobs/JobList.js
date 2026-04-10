import { motion } from 'framer-motion';
import { Trash2, Clock, CheckCircle } from 'lucide-react';
import { Button } from '@/components/ui/button';

const JobList = ({ jobs, loading, deleteJob }) => {
  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-20">
        <motion.div animate={{ rotate: 360 }} transition={{ duration: 1, repeat: Infinity, ease: 'linear' }} className="w-12 h-12 border-4 border-[#002FA7] border-t-transparent rounded-full mb-4" />
        <p className="text-muted-foreground">Loading schedules...</p>
      </div>
    );
  }

  if (jobs.length === 0) {
    return (
      <div className="text-center py-20 border border-dashed border-border rounded-sm">
        <p className="text-lg text-muted-foreground mb-4">No scheduled jobs found</p>
        <p className="text-sm text-muted-foreground/60">Create a new job to automate your intelligence pipeline.</p>
      </div>
    );
  }

  return (
    <div className="grid gap-6">
      {jobs.map((job, i) => (
        <motion.div
          key={job.id || i}
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: i * 0.1 }}
          className="group border border-border p-6 bg-card hover:shadow-lg transition-all duration-300"
        >
          <div className="flex items-center justify-between">
            <div className="flex-1">
              <div className="flex items-center space-x-3 mb-2">
                <h3 className="text-xl font-bold text-foreground" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>
                  {job.name}
                </h3>
                <span className="px-2 py-0.5 bg-muted text-muted-foreground text-[10px] font-bold uppercase tracking-widest rounded-sm border border-border">
                  {job.schedule} @ {job.time}
                </span>
              </div>
              <p className="text-sm text-muted-foreground mb-4 flex items-center">
                <Clock className="w-4 h-4 mr-2" />
                Next run: {new Date(job.next_run).toLocaleString()}
              </p>
              <div className="flex flex-wrap gap-2">
                {job.urls.slice(0, 3).map((url, idx) => (
                  <span key={`${job.id}-${idx}`} className="px-2 py-1 bg-muted/50 text-[10px] text-muted-foreground rounded-sm border border-border/50">
                    {new URL(url).pathname.replace(/\//g, '')}
                  </span>
                ))}
                {job.urls.length > 3 && (
                  <span className="text-xs text-muted-foreground py-1">+{job.urls.length - 3} more</span>
                )}
              </div>
            </div>
            <div className="flex items-center space-x-2">
              <div className="hidden group-hover:block transition-all opacity-0 group-hover:opacity-100">
                <p className="text-[10px] text-muted-foreground font-bold uppercase tracking-tighter mb-1 text-right">Last Result</p>
                <div className="flex items-center space-x-1 text-[#00A651]">
                  <CheckCircle className="w-3 h-3" />
                  <span className="text-xs font-bold">Success</span>
                </div>
              </div>
              <Button
                onClick={() => deleteJob(job.id)}
                variant="ghost"
                className="text-[#FF3B30] hover:bg-[#FF3B30]/10 hover:text-[#FF3B30]"
              >
                <Trash2 className="w-5 h-5" />
              </Button>
            </div>
          </div>
        </motion.div>
      ))}
    </div>
  );
};

export default JobList;
