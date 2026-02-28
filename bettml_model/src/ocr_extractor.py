"""Extract fixture information from betting screenshots using OCR."""

import cv2
import numpy as np
from PIL import Image
import re
import pytesseract
from typing import List, Dict


class FixtureExtractor:
    """Extract teams, odds, and match info from betting screenshots."""
    
    def __init__(self):
        """Initialize extractor with regex patterns."""
        # Pattern for team matchups: "Team1 vs Team2"
        self.team_pattern = r'([A-Za-z\s\-\.]+)\s+(?:vs|v\.s\.)\s+([A-Za-z\s\-\.]+)'
        # Pattern for odds: decimal numbers like 1.50, 2.75
        self.odds_pattern = r'(\d+\.\d{2})'
        self.id_counter = 0
    
    def preprocess_image(self, image_path):
        """
        Preprocess image for better OCR results.
        
        Args:
            image_path: Path to screenshot
            
        Returns:
            Preprocessed image as numpy array
        """
        # Read image
        img = cv2.imread(image_path)
        if img is None:
            return None
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply histogram equalization for better contrast
        gray = cv2.equalizeHist(gray)
        
        # Denoise
        gray = cv2.medianBlur(gray, 3)
        
        return gray
    
    def extract_text(self, image_path):
        """
        Use OCR to extract all text from screenshot.
        
        Args:
            image_path: Path to screenshot
            
        Returns:
            Extracted text string
        """
        try:
            gray = self.preprocess_image(image_path)
            if gray is None:
                return ""
            
            # Extract text using Tesseract
            text = pytesseract.image_to_string(gray)
            return text
        except Exception as e:
            print(f"OCR Error for {image_path}: {e}")
            return ""
    
    def parse_teams(self, text):
        """
        Extract team names from text.
        
        Args:
            text: Raw OCR text
            
        Returns:
            List of matchups with team names
        """
        matchups = []
        
        # Find all team vs team patterns
        for match in re.finditer(self.team_pattern, text, re.IGNORECASE):
            team1 = match.group(1).strip()
            team2 = match.group(2).strip()
            
            # Filter out noise (very long or very short names)
            if 2 < len(team1) < 40 and 2 < len(team2) < 40:
                matchups.append({
                    'team1': team1,
                    'team2': team2,
                    'line': match.group(0)
                })
        
        return matchups
    
    def extract_odds_for_matchup(self, text, matchup_line):
        """
        Extract odds associated with a specific matchup.
        
        Args:
            text: Raw OCR text
            matchup_line: The matchup line to find odds for
            
        Returns:
            List of odds values
        """
        try:
            start_idx = text.find(matchup_line)
            if start_idx == -1:
                return []
            
            # Get context around matchup (200 characters)
            context = text[start_idx:start_idx + 200]
            
            # Extract all odds from context
            odds = re.findall(self.odds_pattern, context)
            return [float(o) for o in odds]
        except:
            return []
    
    def extract_from_screenshot(self, image_path):
        """
        Complete extraction pipeline: OCR → Parse → Extract Odds.
        
        Args:
            image_path: Path to betting screenshot
            
        Returns:
            List of fixtures with teams and odds
        """
        # Step 1: Extract raw text
        text = self.extract_text(image_path)
        
        if not text:
            print(f"No text extracted from {image_path}")
            return []
        
        # Step 2: Find team matchups
        matchups = self.parse_teams(text)
        
        # Step 3: Extract odds for each matchup
        fixtures = []
        for matchup in matchups:
            self.id_counter += 1
            odds = self.extract_odds_for_matchup(text, matchup['line'])
            
            fixture = {
                'id': self.id_counter,
                'team1': matchup['team1'],
                'team2': matchup['team2'],
                'odds': odds
            }
            fixtures.append(fixture)
        
        return fixtures
