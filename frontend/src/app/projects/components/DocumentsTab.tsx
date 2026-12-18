import React, { useState, useEffect, useRef } from 'react';
import { UploadCloud, File, Trash2, Loader2, Download } from 'lucide-react';
import { Button } from '@/components/ui/button';

interface Document {
  id: string;
  name: string;
  file_path: string;
  created_at: string;
}

export function DocumentsTab({ projectId, token }: { projectId: string; token: string }) {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isUploading, setIsUploading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const fetchDocuments = async () => {
    setIsLoading(true);
    try {
      const res = await fetch(`http://localhost:8000/api/v1/workspace/${projectId}/documents`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.ok) {
        setDocuments(await res.json());
      }
    } catch (e) {
      console.error(e);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, [projectId]);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files || files.length === 0) return;

    setIsUploading(true);
    const formData = new FormData();
    formData.append('file', files[0]);

    try {
      const res = await fetch(`http://localhost:8000/api/v1/workspace/${projectId}/documents/upload`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
        body: formData
      });
      if (res.ok) {
        fetchDocuments();
      }
    } catch (e) {
      console.error(e);
    } finally {
      setIsUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  return (
    <div className="space-y-6">
      {/* Upload Zone */}
      <div 
        className="border-2 border-dashed border-white/20 rounded-xl p-10 bg-black/20 hover:bg-black/40 transition-colors flex flex-col items-center justify-center cursor-pointer group"
        onClick={() => fileInputRef.current?.click()}
      >
        <div className="w-16 h-16 rounded-full bg-primary/20 flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
          {isUploading ? <Loader2 className="w-8 h-8 text-primary animate-spin" /> : <UploadCloud className="w-8 h-8 text-primary" />}
        </div>
        <h3 className="text-xl font-medium text-white mb-2">Upload Project Documents</h3>
        <p className="text-muted-foreground text-sm max-w-md text-center">
          Drag and drop your files here or click to browse. Supported formats: PDF, CSV, JSON, TXT.
        </p>
        <input 
          type="file" 
          ref={fileInputRef} 
          onChange={handleFileUpload} 
          className="hidden" 
          disabled={isUploading}
        />
      </div>

      {/* Document List */}
      <div>
        <h3 className="text-lg font-medium text-white mb-4 flex items-center">
          <File className="w-5 h-5 mr-2 text-muted-foreground" />
          Project Files
        </h3>
        
        {isLoading ? (
          <div className="flex justify-center p-8"><Loader2 className="w-6 h-6 animate-spin text-primary" /></div>
        ) : documents.length === 0 ? (
          <div className="p-8 text-center text-muted-foreground border border-white/5 rounded-lg bg-white/5">
            No documents uploaded yet.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {documents.map(doc => (
              <div key={doc.id} className="p-4 rounded-xl border border-white/10 bg-black/40 hover:bg-white/5 transition-colors flex items-center space-x-4">
                <div className="w-10 h-10 rounded-lg bg-primary/20 flex items-center justify-center flex-shrink-0">
                  <File className="w-5 h-5 text-primary" />
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-white truncate">{doc.name}</p>
                  <p className="text-xs text-muted-foreground truncate">{new Date(doc.created_at).toLocaleString()}</p>
                </div>
                <Button variant="ghost" size="sm" className="h-8 w-8 p-0 text-muted-foreground hover:text-white">
                  <Download className="w-4 h-4" />
                </Button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
