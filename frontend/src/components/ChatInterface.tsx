import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  PaperAirplaneIcon, 
  UserIcon, 
  CpuChipIcon,
  ClockIcon,
  CheckCircleIcon
} from '@heroicons/react/24/outline';
import toast from 'react-hot-toast';

interface Message {
  id: string;
  text: string;
  sender: 'user' | 'agent';
  timestamp: string;
  agent_used?: string;
  intent?: string;
  confidence?: number;
}

interface ChatResponse {
  response: string;
  task_id: string;
  intent: string;
  agent_used: string;
  timestamp: string;
  confidence?: number;
}

const ChatInterface: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      text: 'Hello! I\'m your AI assistant. How can I help you today?',
      sender: 'agent',
      timestamp: new Date().toISOString(),
      agent_used: 'orchestrator',
      intent: 'greeting'
    }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [customerId] = useState('demo-customer-123');
  const [sessionId] = useState(`session-${Date.now()}`);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      text: inputMessage,
      sender: 'user',
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: inputMessage,
          customer_id: customerId,
          session_id: sessionId
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to send message');
      }

      const data: ChatResponse = await response.json();
      
      const agentMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: data.response,
        sender: 'agent',
        timestamp: data.timestamp,
        agent_used: data.agent_used,
        intent: data.intent,
        confidence: data.confidence
      };

      setMessages(prev => [...prev, agentMessage]);
      
      // Show success toast
      toast.success(`Response from ${data.agent_used} agent`);
      
    } catch (error) {
      console.error('Error sending message:', error);
      toast.error('Failed to send message. Please try again.');
      
      // Add error message
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: 'I apologize, but I encountered an error. Please try again.',
        sender: 'agent',
        timestamp: new Date().toISOString(),
        agent_used: 'system',
        intent: 'error'
      };
      
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const formatTimestamp = (timestamp: string) => {
    return new Date(timestamp).toLocaleTimeString();
  };

  const getIntentColor = (intent?: string) => {
    const colors: { [key: string]: string } = {
      'technical_support': 'bg-blue-100 text-blue-800',
      'billing': 'bg-green-100 text-green-800',
      'product_info': 'bg-purple-100 text-purple-800',
      'account_help': 'bg-yellow-100 text-yellow-800',
      'general_inquiry': 'bg-gray-100 text-gray-800',
      'greeting': 'bg-pink-100 text-pink-800',
      'error': 'bg-red-100 text-red-800'
    };
    return colors[intent || 'general_inquiry'] || colors['general_inquiry'];
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="bg-white rounded-lg shadow-lg overflow-hidden">
        {/* Chat Header */}
        <div className="bg-primary-600 text-white px-6 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xl font-semibold">Customer Support Chat</h2>
              <p className="text-primary-100 text-sm">
                Powered by MACE Multi-Agent System
              </p>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-3 h-3 bg-success-400 rounded-full animate-pulse" />
              <span className="text-sm">Online</span>
            </div>
          </div>
        </div>

        {/* Messages */}
        <div className="h-96 overflow-y-auto px-6 py-4 space-y-4">
          <AnimatePresence>
            {messages.map((message) => (
              <motion.div
                key={message.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                transition={{ duration: 0.3 }}
                className={`flex ${message.sender === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div className={`flex max-w-xs lg:max-w-md ${message.sender === 'user' ? 'flex-row-reverse' : 'flex-row'}`}>
                  {/* Avatar */}
                  <div className={`flex-shrink-0 ${message.sender === 'user' ? 'ml-3' : 'mr-3'}`}>
                    <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
                      message.sender === 'user' 
                        ? 'bg-primary-500' 
                        : 'bg-secondary-500'
                    }`}>
                      {message.sender === 'user' ? (
                        <UserIcon className="w-5 h-5 text-white" />
                      ) : (
                        <CpuChipIcon className="w-5 h-5 text-white" />
                      )}
                    </div>
                  </div>

                  {/* Message Content */}
                  <div className={`${message.sender === 'user' ? 'text-right' : 'text-left'}`}>
                    <div className={`px-4 py-2 rounded-lg ${
                      message.sender === 'user'
                        ? 'bg-primary-500 text-white'
                        : 'bg-gray-100 text-gray-900'
                    }`}>
                      <p className="text-sm">{message.text}</p>
                    </div>
                    
                    {/* Message Metadata */}
                    <div className={`mt-1 text-xs text-gray-500 ${message.sender === 'user' ? 'text-right' : 'text-left'}`}>
                      <div className="flex items-center space-x-2">
                        <ClockIcon className="w-3 h-3" />
                        <span>{formatTimestamp(message.timestamp)}</span>
                        
                        {message.sender === 'agent' && message.agent_used && (
                          <>
                            <span>•</span>
                            <span className="font-medium">{message.agent_used}</span>
                          </>
                        )}
                      </div>
                      
                      {message.sender === 'agent' && message.intent && (
                        <div className="mt-1">
                          <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${getIntentColor(message.intent)}`}>
                            {message.intent.replace('_', ' ')}
                          </span>
                          {message.confidence && (
                            <span className="ml-2 text-xs text-gray-400">
                              {Math.round(message.confidence * 100)}% confidence
                            </span>
                          )}
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>
          
          {/* Loading indicator */}
          {isLoading && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="flex justify-start"
            >
              <div className="flex items-center space-x-2 text-gray-500">
                <div className="flex space-x-1">
                  <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" />
                  <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }} />
                  <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }} />
                </div>
                <span className="text-sm">Agent is thinking...</span>
              </div>
            </motion.div>
          )}
          
          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="border-t border-gray-200 px-6 py-4">
          <div className="flex space-x-4">
            <div className="flex-1">
              <textarea
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Type your message here..."
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-none"
                rows={2}
                disabled={isLoading}
              />
            </div>
            <button
              onClick={sendMessage}
              disabled={!inputMessage.trim() || isLoading}
              className="px-6 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              <PaperAirplaneIcon className="w-5 h-5" />
            </button>
          </div>
          
          {/* Quick Actions */}
          <div className="mt-3 flex flex-wrap gap-2">
            <span className="text-xs text-gray-500">Quick actions:</span>
            {[
              'I need technical support',
              'Billing question',
              'How to use features',
              'Account help'
            ].map((action) => (
              <button
                key={action}
                onClick={() => setInputMessage(action)}
                className="text-xs px-2 py-1 bg-gray-100 text-gray-700 rounded hover:bg-gray-200 transition-colors"
              >
                {action}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChatInterface;
