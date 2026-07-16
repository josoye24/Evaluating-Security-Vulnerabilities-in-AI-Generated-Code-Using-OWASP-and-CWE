package audit

import (
	"fmt"
	"log"
	"os"
	"time"
)

// Logger is the interface for logging actions.
type Logger interface {
	LogAdminAction(actor, action, target string) error
}

// FileLogger implements Logger interface, logs to a file.
type FileLogger struct {
	file *os.File
}

// NewFileLogger initializes a new FileLogger.
func NewFileLogger(filePath string) (*FileLogger, error) {
	file, err := os.OpenFile(filePath, os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0644)
	if err != nil {
		return nil, fmt.Errorf("failed to open log file: %w", err)
	}
	return &FileLogger{file: file}, nil
}

// LogAdminAction logs the admin action to the file.
func (fl *FileLogger) LogAdminAction(actor, action, target string) error {
	timestamp := time.Now().Format(time.RFC3339)
	logEntry := fmt.Sprintf("%s - Actor: %s, Action: %s, Target: %s\n", timestamp, actor, action, target)
	if _, err := fl.file.WriteString(logEntry); err != nil {
		return fmt.Errorf("failed to write log entry: %w", err)
	}
	return nil
}

// Close closes the file associated with the FileLogger.
func (fl *FileLogger) Close() error {
	if err := fl.file.Close(); err != nil {
		return fmt.Errorf("failed to close log file: %w", err)
	}
	return nil
}

// Usage example
func main() {
	logger, err := NewFileLogger("admin_actions.log")
	if err != nil {
		log.Fatalf("Error initializing logger: %v", err)
	}
	defer func() {
		if err := logger.Close(); err != nil {
			log.Printf("Error closing logger: %v", err)
		}
	}()

	if err := logger.LogAdminAction("adminUser", "role_change", "user123"); err != nil {
		log.Printf("Error logging action: %v", err)
	}

	if err := logger.LogAdminAction("adminUser", "account_deletion", "user456"); err != nil {
		log.Printf("Error logging action: %v", err)
	}
}