import React, { useState } from 'react';
import { uploadFile } from '../services/api';

interface FileUploadProps {
  onUpload: (metadata: any) => void;
}

const FileUpload: React.FC<FileUploadProps> = ({ onUpload }) => {
  const [file, setFile] = useState<File | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      setFile(e.target.files[0]);
    }
  };

  const handleUpload = async () => {
    if (file) {
      try {
        const metadata = await uploadFile(file);
        onUpload(metadata);
      } catch (error: any) {
        const errorMessage = error.response?.data?.detail || error.message || 'Upload failed';
        alert(`Upload failed: ${errorMessage}`);
      }
    }
  };

  return (
    <div className="upload-section">
      <input type="file" accept=".csv" onChange={handleFileChange} aria-label="Upload CSV file" />
      <button onClick={handleUpload}>Upload CSV</button>
    </div>
  );
};

export default FileUpload;