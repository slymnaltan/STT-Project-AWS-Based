import { useState, useRef } from 'react'
import axios from 'axios'
import './App.css'

function App() {
  const [file, setFile] = useState(null)
  const [transcribedText, setTranscribedText] = useState('')
  const [summary, setSummary] = useState('')
  const [status, setStatus] = useState('idle') // idle, uploading, transcribing, summarizing, generating_pdf, error
  const [errorMSG, setErrorMSG] = useState('')

  const fileInputRef = useRef(null)

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0])
      setStatus('idle')
      setTranscribedText('')
      setSummary('')
      setErrorMSG('')
    }
  }

  const handleUploadClick = () => {
    fileInputRef.current.click()
  }

  const handleTranscribe = async () => {
    if (!file) return

    setStatus('transcribing')
    setErrorMSG('')

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await axios.post('/transcribe', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })
      setTranscribedText(response.data.text)
      setStatus('done_transcribe')
    } catch (error) {
      console.error(error)
      setErrorMSG('Error during transcription. Ensure backend is running.')
      setStatus('error')
    }
  }

  const handleSummarize = async () => {
    if (!transcribedText) return
    setStatus('summarizing')
    try {
      const response = await axios.post('/summarize', { text: transcribedText })
      setSummary(response.data.summary)
      setStatus('done_summarize')
    } catch (error) {
      console.error(error)
      setErrorMSG('Error during summarization.')
      setStatus('error')
    }
  }

  const handleDownloadPDF = async () => {
    if (!transcribedText) return

    // Status purely for UI feedback
    const prevStatus = status
    setStatus('generating_pdf')

    try {
      const response = await axios.post('/generate-pdf',
        { text: transcribedText, summary: summary },
        { responseType: 'blob' }
      )

      // Create Object URL
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', 'transcription_report.pdf')
      document.body.appendChild(link)
      link.click()
      link.remove()

      setStatus(prevStatus) // Revert status
    } catch (error) {
      console.error(error)
      setErrorMSG('Error generating PDF.')
      setStatus('error')
    }
  }

  return (
    <div className="container">
      <h1 className="title">AI Transcriber</h1>
      <p className="subtitle">Transform your audio & video into text instantly</p>

      <div className="main-layout">

        {/* Left Side: Upload */}
        <div className="glass-card">
          <h2>Upload File</h2>
          <div
            className={`upload-area ${file ? 'active' : ''}`}
            onClick={handleUploadClick}
          >
            <input
              type="file"
              ref={fileInputRef}
              onChange={handleFileChange}
              style={{ display: 'none' }}
              accept="audio/*,video/*,.mkv,.avi,.mov,.mp4,.wmv,.flv,.webm"
            />
            <div className="upload-icon">📂</div>
            {file ? (
              <span className="file-name">{file.name}</span>
            ) : (
              <span>Click to Upload Audio or Video</span>
            )}
            <span style={{ fontSize: '0.8rem', opacity: 0.6, marginTop: '10px' }}>Supported formats: mp3, wav, mp4, mov, mkv...</span>
          </div>

          <button
            className="btn-primary"
            onClick={handleTranscribe}
            disabled={!file || status === 'transcribing'}
          >
            {status === 'transcribing' ? (
              <>
                <span className="loader"></span> Processing...
              </>
            ) : 'Transcribe Media'}
          </button>

          {errorMSG && <p style={{ color: '#ff4d4d', marginTop: '10px' }}>{errorMSG}</p>}
        </div>

        {/* Right Side: Results */}
        <div className="glass-card">
          <h2>Transcription Results</h2>
          <textarea
            className="text-output-area"
            value={transcribedText}
            onChange={(e) => setTranscribedText(e.target.value)}
            placeholder="Your transcription will appear here..."
          />

          <div className="actions-row">
            {transcribedText && (
              <>
                <button
                  className="btn-secondary"
                  onClick={handleSummarize}
                  disabled={status === 'summarizing'}
                >
                  {status === 'summarizing' ? 'Summarizing...' : '✨ Summarize'}
                </button>

                <button
                  className="btn-secondary"
                  onClick={handleDownloadPDF}
                  style={{ background: 'rgba(255,50,50,0.2)' }}
                >
                  📥 PDF
                </button>
              </>
            )}
          </div>

          {summary && (
            <div className="summary-section">
              <h3>Summary</h3>
              <p>{summary}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default App
