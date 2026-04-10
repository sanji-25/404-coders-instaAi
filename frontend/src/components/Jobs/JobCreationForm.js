import { motion } from 'framer-motion';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Loader } from 'lucide-react';

const JobCreationForm = ({ 
  name, 
  setName, 
  urls, 
  setUrls, 
  schedule, 
  setSchedule, 
  time, 
  setTime, 
  creating, 
  createJob 
}) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      className="border border-border p-8 bg-card mb-8"
    >
      <h2 className="text-2xl font-bold text-foreground mb-6" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>
        Create Scheduled Job
      </h2>
      
      <div className="space-y-6">
        <div>
          <Label htmlFor="job-name" className="text-sm font-medium text-foreground mb-2 block">
            Job Name
          </Label>
          <Input
            id="job-name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Daily competitor analysis"
            className="rounded-sm"
          />
        </div>

        <div>
          <Label htmlFor="job-urls" className="text-sm font-medium text-foreground mb-2 block">
            Instagram URLs (one per line)
          </Label>
          <Textarea
            id="job-urls"
            value={urls}
            onChange={(e) => setUrls(e.target.value)}
            placeholder="https://instagram.com/nike&#10;https://instagram.com/adidas"
            className="min-h-[120px] font-mono text-sm"
          />
        </div>

        <div className="grid md:grid-cols-2 gap-6">
          <div>
            <Label className="text-sm font-medium text-foreground mb-2 block">
              Frequency
            </Label>
            <Select value={schedule} onValueChange={setSchedule}>
              <SelectTrigger className="rounded-sm">
                <SelectValue placeholder="Select frequency" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="daily">Daily</SelectItem>
                <SelectItem value="weekly">Weekly</SelectItem>
                <SelectItem value="monthly">Monthly</SelectItem>
              </SelectContent>
            </Select>
          </div>

          <div>
            <Label htmlFor="job-time" className="text-sm font-medium text-foreground mb-2 block">
              Execution Time
            </Label>
            <Input
              id="job-time"
              type="time"
              value={time}
              onChange={(e) => setTime(e.target.value)}
              className="rounded-sm"
            />
          </div>
        </div>

        <Button
          onClick={createJob}
          disabled={!name || !urls || creating}
          className="w-full bg-[#002FA7] hover:bg-[#001F75] text-white py-6 text-base font-bold"
        >
          {creating ? (
            <>
              <Loader className="w-5 h-5 mr-2 animate-spin" />
              Creating Job...
            </>
          ) : (
            'Initialize Intelligence Schedule'
          )}
        </Button>
      </div>
    </motion.div>
  );
};

export default JobCreationForm;
