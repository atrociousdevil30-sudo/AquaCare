// Main JavaScript file for Smart Aquaculture Advisory System

const API_BASE_URL = 'http://localhost:8000';

// Text-to-Speech for voice output
function speakText(text, lang = 'en-IN') {
    if ('speechSynthesis' in window) {
        // Cancel any ongoing speech
        window.speechSynthesis.cancel();
        
        const utterance = new SpeechSynthesisUtterance(text);
        utterance.lang = lang;
        utterance.rate = 0.9; // Slightly slower for clarity
        utterance.pitch = 1;
        
        window.speechSynthesis.speak(utterance);
    }
}

// Language management
function setLanguage(lang) {
    localStorage.setItem('language', lang);
    return lang;
}

function getLanguage() {
    return localStorage.getItem('language') || 'en';
}

// API helper functions with offline fallback
async function fetchAPI(endpoint, options = {}) {
    // Include language in cache key to prevent showing wrong language data
    const currentLang = getLanguage();
    const cacheKey = `${endpoint}:${currentLang}`;
    
    // Check if offline
    if (!navigator.onLine) {
        console.log('Offline mode - checking cache...');
        const cached = await offlineStorage.getCachedResult(cacheKey);
        if (cached) {
            return cached.data;
        }
        throw new Error('offline');
    }

    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            headers: {
                'Content-Type': 'application/json',
            },
            ...options
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        // Cache successful responses with language-specific key
        await offlineStorage.cacheResult(cacheKey, data);
        return data;
    } catch (error) {
        console.error('API Error:', error);
        if (error.message === 'offline') {
            throw error;
        }
        // Try to get cached data on network error
        const cached = await offlineStorage.getCachedResult(cacheKey);
        if (cached) {
            return cached.data;
        }
        throw error;
    }
}

async function postAPI(endpoint, data) {
    return fetchAPI(endpoint, {
        method: 'POST',
        body: JSON.stringify(data)
    });
}

// Chatbot functions
async function sendChatMessage(message, language = 'en') {
    return postAPI('/api/chatbot/message', {
        message,
        language,
        farmer_id: 'demo_user'
    });
}

// Disease functions
async function diagnoseDisease(symptoms, fishType, language = 'en', waterTemp = null) {
    return postAPI('/api/disease/diagnose', {
        symptoms,
        fish_type: fishType,
        water_temperature: waterTemp,
        language
    });
}

async function getSymptoms(language = 'en') {
    return fetchAPI(`/api/disease/symptoms?language=${language}`);
}

async function getFishTypes() {
    return fetchAPI('/api/disease/fish-types');
}

// Feeding functions
async function getFeedingRecommendation(data) {
    return postAPI('/api/feeding/recommend', data);
}

async function getFeedingFishTypes() {
    return fetchAPI('/api/feeding/fish-types');
}

// Water quality functions
async function analyzeWaterQuality(data) {
    return postAPI('/api/water-quality/analyze', data);
}

async function getParametersGuide(language = 'en') {
    return fetchAPI(`/api/water-quality/parameters-guide?language=${language}`);
}

// Dashboard functions
async function getDashboardSummary(farmerId, language = 'en') {
    return fetchAPI(`/api/dashboard/summary/${farmerId}?language=${language}`);
}

async function getAlertHistory(farmerId, resolved = null) {
    const url = resolved !== null 
        ? `/api/dashboard/alerts/${farmerId}?resolved=${resolved}`
        : `/api/dashboard/alerts/${farmerId}`;
    return fetchAPI(url);
}

async function getPondDetails(farmerId) {
    return fetchAPI(`/api/dashboard/ponds/${farmerId}`);
}

// Alert functions
async function getActiveAlerts(farmerId, language = 'en') {
    return fetchAPI(`/api/alerts/active/${farmerId}?language=${language}`);
}

async function acknowledgeAlert(alertId) {
    return postAPI(`/api/alerts/acknowledge/${alertId}`, {});
}

async function getAlertConfig(farmerId) {
    return fetchAPI(`/api/alerts/config/${farmerId}`);
}

async function configureAlerts(config) {
    return postAPI('/api/alerts/configure', config);
}

async function triggerAlert(alertType, pondId, farmerId, details = {}) {
    const url = `/api/alerts/trigger?alert_type=${alertType}&pond_id=${pondId}&farmer_id=${farmerId}`;
    return postAPI(url, details);
}

// Utility functions
function showLoading(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.innerHTML = `
            <div class="loading-container">
                <div class="spinner"></div>
            </div>
        `;
    }
}

function hideLoading(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.innerHTML = '';
    }
}

function showError(elementId, message) {
    const element = document.getElementById(elementId);
    if (element) {
        element.innerHTML = `
            <div class="result-card danger">
                <i class="fas fa-exclamation-triangle"></i> ${message}
            </div>
        `;
    }
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString();
}

function getStatusColor(status) {
    const colors = {
        'optimal': 'green',
        'good': 'green',
        'excellent': 'green',
        'warning': 'orange',
        'elevated': 'orange',
        'critical': 'red',
        'dangerous': 'red',
        'low': 'orange',
        'high': 'orange'
    };
    return colors[status] || 'gray';
}

// Navigation active state
function setActiveNavItem() {
    const currentPage = window.location.pathname.split('/').pop() || 'index.html';
    const navLinks = document.querySelectorAll('.nav-menu a');
    
    navLinks.forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href') === currentPage) {
            link.classList.add('active');
        }
    });
}

// Real-time Translation Service
class TranslationService {
    constructor() {
        this.cache = new Map();
        this.currentLanguage = getLanguage();
        this.pageTranslations = {};
    }

    async translateText(text, targetLang = this.currentLanguage, sourceLang = 'en') {
        if (!text || targetLang === 'en' || targetLang === sourceLang) {
            return text;
        }

        // Check cache
        const cacheKey = `${sourceLang}:${targetLang}:${text}`;
        if (this.cache.has(cacheKey)) {
            return this.cache.get(cacheKey);
        }

        try {
            const response = await fetch(`${API_BASE_URL}/api/translation/translate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    text: text,
                    target_language: targetLang,
                    source_language: sourceLang
                })
            });

            if (!response.ok) throw new Error('Translation failed');

            const data = await response.json();
            const translated = data.translated_text || text;

            // Cache result
            this.cache.set(cacheKey, translated);
            return translated;
        } catch (error) {
            console.error('Translation error:', error);
            return text; // Fallback to original
        }
    }

    async loadPageTranslations(pageName, language) {
        try {
            const response = await fetch(
                `${API_BASE_URL}/api/translation/translate-page/${pageName}?language=${language}`
            );
            if (response.ok) {
                const data = await response.json();
                this.pageTranslations = data.translations || {};
                return this.pageTranslations;
            }
        } catch (error) {
            console.error('Failed to load page translations:', error);
        }
        return {};
    }

    getTranslation(key) {
        return this.pageTranslations[key] || key;
    }

    clearCache() {
        this.cache.clear();
        this.pageTranslations = {};
    }

    setLanguage(lang) {
        this.currentLanguage = lang;
        this.clearCache();
        setLanguage(lang);
    }
}

// Create singleton instance
const translationService = new TranslationService();

// Translation helper functions
async function translateBatch(texts, targetLang, sourceLang = 'en') {
    try {
        const response = await fetch(`${API_BASE_URL}/api/translation/translate-batch`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                texts: texts,
                target_language: targetLang,
                source_language: sourceLang
            })
        });
        const data = await response.json();
        return data.translations || [];
    } catch (error) {
        console.error('Batch translation error:', error);
        return texts.map(t => ({ original: t, translated: t, success: false }));
    }
}

async function getSupportedLanguages() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/translation/languages`);
        const data = await response.json();
        return data.languages || [];
    } catch (error) {
        console.error('Failed to get languages:', error);
        return [
            { code: 'en', name: 'English', native_name: 'English' },
            { code: 'kn', name: 'Kannada', native_name: 'ಕನ್ನಡ' },
            { code: 'hi', name: 'Hindi', native_name: 'हिंदी' },
            { code: 'te', name: 'Telugu', native_name: 'తెలుగు' },
            { code: 'ta', name: 'Tamil', native_name: 'தமிழ்' },
            { code: 'ml', name: 'Malayalam', native_name: 'മലയാളം' }
        ];
    }
}

// Service Worker Registration for Offline Support
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js')
            .then((registration) => {
                console.log('SW registered:', registration);
            })
            .catch((error) => {
                console.log('SW registration failed:', error);
            });
    });
}

// Audio Playback / Text-to-Speech Service
class AudioService {
    constructor() {
        this.synth = window.speechSynthesis;
        this.currentUtterance = null;
        this.isPlaying = false;
        this.enabled = localStorage.getItem('audioEnabled') === 'true';
        this.rate = 0.9; // Slightly slower for clarity
        this.pitch = 1;
    }

    speak(text, lang = 'en') {
        if (!this.enabled || !this.synth) return;

        // Cancel any ongoing speech
        this.stop();

        const utterance = new SpeechSynthesisUtterance(text);
        utterance.lang = this.getLangCode(lang);
        utterance.rate = this.rate;
        utterance.pitch = this.pitch;
        utterance.volume = 1;

        utterance.onstart = () => {
            this.isPlaying = true;
            this.updateAudioIcon('playing');
        };

        utterance.onend = () => {
            this.isPlaying = false;
            this.currentUtterance = null;
            this.updateAudioIcon('stopped');
        };

        utterance.onerror = (event) => {
            console.error('Speech error:', event);
            this.isPlaying = false;
            this.updateAudioIcon('error');
        };

        this.currentUtterance = utterance;
        this.synth.speak(utterance);
    }

    stop() {
        if (this.synth) {
            this.synth.cancel();
            this.isPlaying = false;
            this.currentUtterance = null;
            this.updateAudioIcon('stopped');
        }
    }

    toggle() {
        this.enabled = !this.enabled;
        localStorage.setItem('audioEnabled', this.enabled);
        if (!this.enabled) {
            this.stop();
        }
        return this.enabled;
    }

    isEnabled() {
        return this.enabled;
    }

    getLangCode(lang) {
        const langMap = {
            'en': 'en-IN',
            'kn': 'kn-IN',
            'hi': 'hi-IN',
            'te': 'te-IN',
            'ta': 'ta-IN',
            'ml': 'ml-IN'
        };
        return langMap[lang] || 'en-IN';
    }

    updateAudioIcon(status) {
        const icon = document.getElementById('audioToggleIcon');
        if (icon) {
            icon.className = status === 'playing' ? 'fas fa-volume-up' :
                           status === 'error' ? 'fas fa-volume-mute' : 'fas fa-volume-off';
        }
    }
}

// Create singleton instance
const audioService = new AudioService();

// Offline Storage for Form Data and Cached Responses
class OfflineStorage {
    constructor() {
        this.dbName = 'AquacultureDB';
        this.dbVersion = 2;
        this.db = null;
    }

    async init() {
        return new Promise((resolve, reject) => {
            const request = indexedDB.open(this.dbName, this.dbVersion);
            
            request.onerror = () => reject(request.error);
            request.onsuccess = () => {
                this.db = request.result;
                resolve(this.db);
            };
            
            request.onupgradeneeded = (event) => {
                const db = event.target.result;
                if (!db.objectStoreNames.contains('offlineForms')) {
                    db.createObjectStore('offlineForms', { keyPath: 'id', autoIncrement: true });
                }
                if (!db.objectStoreNames.contains('cachedResults')) {
                    db.createObjectStore('cachedResults', { keyPath: 'key' });
                }
                if (!db.objectStoreNames.contains('diseaseData')) {
                    db.createObjectStore('diseaseData', { keyPath: 'id' });
                }
                if (!db.objectStoreNames.contains('feedingData')) {
                    db.createObjectStore('feedingData', { keyPath: 'id' });
                }
                if (!db.objectStoreNames.contains('chatHistory')) {
                    db.createObjectStore('chatHistory', { keyPath: 'id', autoIncrement: true });
                }
            };
        });
    }

    async saveOfflineForm(data) {
        if (!this.db) await this.init();
        return new Promise((resolve, reject) => {
            const transaction = this.db.transaction(['offlineForms'], 'readwrite');
            const store = transaction.objectStore('offlineForms');
            const request = store.add({
                data: data,
                timestamp: new Date().toISOString(),
                synced: false
            });
            request.onsuccess = () => resolve(request.result);
            request.onerror = () => reject(request.error);
        });
    }

    async getCachedResult(key) {
        if (!this.db) await this.init();
        return new Promise((resolve, reject) => {
            const transaction = this.db.transaction(['cachedResults'], 'readonly');
            const store = transaction.objectStore('cachedResults');
            const request = store.get(key);
            request.onsuccess = () => resolve(request.result);
            request.onerror = () => reject(request.error);
        });
    }

    async cacheResult(key, data) {
        if (!this.db) await this.init();
        return new Promise((resolve, reject) => {
            const transaction = this.db.transaction(['cachedResults'], 'readwrite');
            const store = transaction.objectStore('cachedResults');
            const request = store.put({
                key: key,
                data: data,
                timestamp: new Date().toISOString()
            });
            request.onsuccess = () => resolve(request.result);
            request.onerror = () => reject(request.error);
        });
    }

    async saveDiseaseData(data) {
        if (!this.db) await this.init();
        return new Promise((resolve, reject) => {
            const transaction = this.db.transaction(['diseaseData'], 'readwrite');
            const store = transaction.objectStore('diseaseData');
            const request = store.put(data);
            request.onsuccess = () => resolve(request.result);
            request.onerror = () => reject(request.error);
        });
    }

    async getDiseaseData(id) {
        if (!this.db) await this.init();
        return new Promise((resolve, reject) => {
            const transaction = this.db.transaction(['diseaseData'], 'readonly');
            const store = transaction.objectStore('diseaseData');
            const request = store.get(id);
            request.onsuccess = () => resolve(request.result);
            request.onerror = () => reject(request.error);
        });
    }

    async getAllDiseaseData() {
        if (!this.db) await this.init();
        return new Promise((resolve, reject) => {
            const transaction = this.db.transaction(['diseaseData'], 'readonly');
            const store = transaction.objectStore('diseaseData');
            const request = store.getAll();
            request.onsuccess = () => resolve(request.result);
            request.onerror = () => reject(request.error);
        });
    }

    async saveFeedingData(data) {
        if (!this.db) await this.init();
        return new Promise((resolve, reject) => {
            const transaction = this.db.transaction(['feedingData'], 'readwrite');
            const store = transaction.objectStore('feedingData');
            const request = store.put(data);
            request.onsuccess = () => resolve(request.result);
            request.onerror = () => reject(request.error);
        });
    }

    async getFeedingData(id) {
        if (!this.db) await this.init();
        return new Promise((resolve, reject) => {
            const transaction = this.db.transaction(['feedingData'], 'readonly');
            const store = transaction.objectStore('feedingData');
            const request = store.get(id);
            request.onsuccess = () => resolve(request.result);
            request.onerror = () => reject(request.error);
        });
    }

    async saveChatMessage(message) {
        if (!this.db) await this.init();
        return new Promise((resolve, reject) => {
            const transaction = this.db.transaction(['chatHistory'], 'readwrite');
            const store = transaction.objectStore('chatHistory');
            const request = store.add({
                ...message,
                timestamp: new Date().toISOString()
            });
            request.onsuccess = () => resolve(request.result);
            request.onerror = () => reject(request.error);
        });
    }

    async getChatHistory() {
        if (!this.db) await this.init();
        return new Promise((resolve, reject) => {
            const transaction = this.db.transaction(['chatHistory'], 'readonly');
            const store = transaction.objectStore('chatHistory');
            const request = store.getAll();
            request.onsuccess = () => resolve(request.result);
            request.onerror = () => reject(request.error);
        });
    }
}

const offlineStorage = new OfflineStorage();

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    setActiveNavItem();
    
    // Set language selector to saved value
    const languageSelect = document.getElementById('languageSelect');
    if (languageSelect) {
        const savedLang = getLanguage();
        languageSelect.value = savedLang;
    }

    // Initialize offline storage
    offlineStorage.init().catch(console.error);

    // Add audio toggle button to navigation if not present
    addAudioToggleButton();

    // Setup offline/online detection
    setupOfflineDetection();
});

// Offline/Online Detection
function setupOfflineDetection() {
    const indicator = document.getElementById('offlineIndicator');
    
    function updateOfflineStatus() {
        if (!navigator.onLine) {
            if (indicator) {
                indicator.classList.remove('hidden');
                indicator.classList.remove('online');
                indicator.innerHTML = '<i class="fas fa-wifi-slash"></i><span>You are offline. Using cached data.</span>';
            }
        } else {
            if (indicator) {
                indicator.classList.add('online');
                indicator.innerHTML = '<i class="fas fa-wifi"></i><span>You are online!</span>';
                setTimeout(() => {
                    indicator.classList.add('hidden');
                }, 3000);
            }
            // Sync any pending data when coming back online
            syncPendingData();
        }
    }

    // Initial check
    updateOfflineStatus();

    // Listen for online/offline events
    window.addEventListener('online', updateOfflineStatus);
    window.addEventListener('offline', updateOfflineStatus);
}

// Sync pending data when connection restored
async function syncPendingData() {
    try {
        // Check if offlineStorage is initialized
        if (!offlineStorage || !offlineStorage.db) {
            console.log('Offline storage not initialized, skipping sync');
            return;
        }

        // Get all unsynced forms
        const transaction = offlineStorage.db.transaction(['offlineForms'], 'readwrite');
        const store = transaction.objectStore('offlineForms');
        const request = store.getAll();
        
        request.onsuccess = async () => {
            const forms = request.result.filter(f => !f.synced);
            for (const form of forms) {
                try {
                    // Try to resubmit the form
                    await fetchAPI(form.data.endpoint, {
                        method: form.data.method || 'POST',
                        body: JSON.stringify(form.data.body)
                    });
                    // Mark as synced
                    form.synced = true;
                    await offlineStorage.saveOfflineForm(form);
                } catch (error) {
                    console.error('Failed to sync form:', error);
                }
            }
        };
    } catch (error) {
        console.error('Sync error:', error);
    }
}

function addAudioToggleButton() {
    const nav = document.querySelector('.navbar');
    if (nav && !document.getElementById('audioToggleBtn')) {
        const audioBtn = document.createElement('button');
        audioBtn.id = 'audioToggleBtn';
        audioBtn.className = 'btn-icon';
        audioBtn.innerHTML = `<i id="audioToggleIcon" class="fas ${audioService.isEnabled() ? 'fa-volume-up' : 'fa-volume-off'}"></i>`;
        audioBtn.title = audioService.isEnabled() ? 'Audio On - Click to mute' : 'Audio Off - Click to enable';
        audioBtn.onclick = () => {
            const enabled = audioService.toggle();
            audioBtn.innerHTML = `<i id="audioToggleIcon" class="fas ${enabled ? 'fa-volume-up' : 'fa-volume-off'}"></i>`;
            audioBtn.title = enabled ? 'Audio On - Click to mute' : 'Audio Off - Click to enable';
        };
        
        // Insert after language selector
        const langSelector = nav.querySelector('.language-selector');
        if (langSelector) {
            langSelector.appendChild(audioBtn);
        }
    }
}

// Export functions for use in other scripts
window.AquacultureAPI = {
    setLanguage,
    getLanguage,
    fetchAPI,
    postAPI,
    sendChatMessage,
    diagnoseDisease,
    getSymptoms,
    getFishTypes,
    getFeedingRecommendation,
    getFeedingFishTypes,
    analyzeWaterQuality,
    getParametersGuide,
    getDashboardSummary,
    getAlertHistory,
    getPondDetails,
    getActiveAlerts,
    acknowledgeAlert,
    getAlertConfig,
    configureAlerts,
    triggerAlert,
    showLoading,
    hideLoading,
    showError,
    formatDate,
    getStatusColor,
    audioService,
    offlineStorage,
    speak: (text, lang) => audioService.speak(text, lang),
    stopAudio: () => audioService.stop(),
    toggleAudio: () => audioService.toggle(),
    translationService,
    translateBatch,
    getSupportedLanguages
};
