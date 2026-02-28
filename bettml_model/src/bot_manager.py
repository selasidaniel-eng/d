"""Bot manager - Integrates betting bot with prediction model."""

import os
import json
import logging
from datetime import datetime
from pathlib import Path

from betting_bot import BettingBot
from credential_manager import CredentialManager
from config import DATA_RAW_DIR

logger = logging.getLogger(__name__)


class BotManager:
    """Manage betting bot operations and result tracking."""
    
    def __init__(self, username=None, password=None):
        """
        Initialize bot manager.
        
        Args:
            username: SportyBet username (from config or env vars)
            password: SportyBet password (from config or env vars)
        """
        self.username = username or os.getenv('SPORTYBET_USERNAME')
        self.password = password or os.getenv('SPORTYBET_PASSWORD')
        self.bot = None
        self.history_file = os.path.join(DATA_RAW_DIR, 'bot_history.json')
        self.history = self._load_history()
    
    def _load_history(self):
        """Load betting history from file."""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error loading history: {e}")
                return {'bets': [], 'results': []}
        return {'bets': [], 'results': []}
    
    def _save_history(self):
        """Save betting history to file."""
        try:
            with open(self.history_file, 'w') as f:
                json.dump(self.history, f, indent=2, default=str)
        except Exception as e:
            logger.error(f"Error saving history: {e}")
    
    def start_bot(self, headless=False, driver_path=None):
        """
        Start betting bot.
        
        Args:
            headless: Run in headless mode
            driver_path: Path to Chrome driver
            
        Returns:
            bool: True if bot started successfully
        """
        if not self.username or not self.password:
            logger.error("Username and password required. Set SPORTYBET_USERNAME and SPORTYBET_PASSWORD env vars")
            return False
        
        try:
            self.bot = BettingBot(self.username, self.password, driver_path, headless)
            logger.info("Bot started successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to start bot: {e}")
            return False
    
    def stop_bot(self):
        """Stop betting bot."""
        if self.bot:
            self.bot.stop_driver()
            self.bot = None
    
    def place_automated_bet(self, fixture_data, confidence_score=None):
        """
        Place bet based on fixture prediction.
        
        Args:
            fixture_data: Dictionary with fixture info {team1, team2, odds, predictions}
            confidence_score: Model confidence (0-1)
            
        Returns:
            dict: Bet placement result
        """
        if not self.bot:
            logger.error("Bot not started")
            return None
        
        try:
            # Extract odds for most confident prediction
            odds = fixture_data.get('odds', [2.0])[0]
            amount = self._calculate_bet_amount(confidence_score)
            
            logger.info(f"Placing bet on {fixture_data['team1']} vs {fixture_data['team2']}")
            
            if self.bot.place_bet(odds=odds, amount=amount):
                bet_record = {
                    'timestamp': datetime.now().isoformat(),
                    'fixture': fixture_data,
                    'odds': odds,
                    'amount': amount,
                    'confidence': confidence_score,
                    'status': 'placed'
                }
                self.history['bets'].append(bet_record)
                self._save_history()
                return bet_record
            
            return None
            
        except Exception as e:
            logger.error(f"Error placing automated bet: {e}")
            return None
    
    def _calculate_bet_amount(self, confidence_score):
        """
        Calculate bet amount based on confidence.
        
        Args:
            confidence_score: Model confidence (0-1)
            
        Returns:
            float: Recommended bet amount
        """
        base_amount = 100  # Base bet in local currency
        
        if not confidence_score:
            return base_amount
        
        # Scale bet based on confidence
        # Low confidence: min bet, high confidence: max bet
        min_bet = 50
        max_bet = 500
        
        scaled = min_bet + (confidence_score * (max_bet - min_bet))
        return round(scaled, 2)
    
    def process_result(self, result_info, prediction_correct=None):
        """
        Process betting result and organize into training data.
        
        Args:
            result_info: Result dict from bot.monitor_result()
            prediction_correct: True if prediction was correct, None to ask user
            
        Returns:
            str: Path to organized result
        """
        if not self.bot:
            logger.error("Bot not started")
            return None
        
        try:
            if prediction_correct is None:
                # Manual labeling required
                print(f"\nResult screenshot: {result_info['screenshot']}")
                print("Was the prediction correct? (yes/no)")
                response = input("> ").strip().lower()
                prediction_correct = response.startswith('y')
            
            # Organize result
            organized_path = self.bot.organize_results(result_info, won=prediction_correct)
            
            # Record in history
            result_record = {
                'timestamp': datetime.now().isoformat(),
                'match_id': result_info['match_id'],
                'correct': prediction_correct,
                'screenshot_path': organized_path,
                'status': 'labeled'
            }
            self.history['results'].append(result_record)
            self._save_history()
            
            return organized_path
            
        except Exception as e:
            logger.error(f"Error processing result: {e}")
            return None
    
    def get_statistics(self):
        """Get bot statistics."""
        stats = {
            'total_bets': len(self.history['bets']),
            'total_results': len(self.history['results']),
            'correct_predictions': sum(1 for r in self.history['results'] if r.get('correct')),
            'win_rate': 0,
            'training_data_ready': {}
        }
        
        if stats['total_results'] > 0:
            stats['win_rate'] = stats['correct_predictions'] / stats['total_results']
        
        # Check organized data
        sure_hit_dir = os.path.join(DATA_RAW_DIR, 'sure_hit')
        not_sure_dir = os.path.join(DATA_RAW_DIR, 'not_sure_hit')
        
        stats['training_data_ready'] = {
            'sure_hit': len(os.listdir(sure_hit_dir)) if os.path.exists(sure_hit_dir) else 0,
            'not_sure_hit': len(os.listdir(not_sure_dir)) if os.path.exists(not_sure_dir) else 0
        }
        
        return stats
    
    def get_pending_results(self):
        """Get results awaiting manual label."""
        if not self.bot:
            return []
        
        pending_dir = self.bot.results_dir
        if not os.path.exists(pending_dir):
            return []
        
        pending = []
        for filename in os.listdir(pending_dir):
            if filename.endswith('.png'):
                filepath = os.path.join(pending_dir, filename)
                pending.append({
                    'filename': filename,
                    'filepath': filepath,
                    'timestamp': os.path.getmtime(filepath)
                })
        
        return sorted(pending, key=lambda x: x['timestamp'], reverse=True)
    
    def interactive_session(self):
        """Interactive bot control session."""
        print("\n" + "="*50)
        print("SPORTYBET BETTING BOT - INTERACTIVE SESSION")
        print("="*50)
        
        if not self.start_bot(headless=False):
            print("Failed to start bot")
            return
        
        try:
            while True:
                print("\nOptions:")
                print("1. Place manual bet")
                print("2. Monitor result")
                print("3. View pending results")
                print("4. Process pending results (label)")
                print("5. View statistics")
                print("6. Stop session")
                
                choice = input("> ").strip()
                
                if choice == "1":
                    print("\n--- Place Bet ---")
                    odds = float(input("Enter odds: "))
                    amount = float(input("Enter amount: "))
                    self.bot.place_bet(odds=odds, amount=amount)
                
                elif choice == "2":
                    print("\n--- Monitor Result ---")
                    match_id = input("Enter match ID: ")
                    result = self.bot.monitor_result(match_id)
                    if result:
                        print(f"Result: {result}")
                
                elif choice == "3":
                    print("\n--- Pending Results ---")
                    pending = self.get_pending_results()
                    for i, p in enumerate(pending, 1):
                        print(f"{i}. {p['filename']}")
                
                elif choice == "4":
                    print("\n--- Process Results ---")
                    pending = self.get_pending_results()
                    for p in pending:
                        print(f"\nReview: {p['filename']}")
                        response = input("Correct prediction? (yes/no/skip): ").strip().lower()
                        if response.startswith('y'):
                            self.process_result({'screenshot': p['filename'], 'match_id': 'manual'}, True)
                        elif response.startswith('n'):
                            self.process_result({'screenshot': p['filename'], 'match_id': 'manual'}, False)
                
                elif choice == "5":
                    print("\n--- Statistics ---")
                    stats = self.get_statistics()
                    for key, value in stats.items():
                        print(f"{key}: {value}")
                
                elif choice == "6":
                    break
        
        finally:
            self.stop_bot()
            print("\nSession closed")


if __name__ == "__main__":
    manager = BotManager()
    manager.interactive_session()
