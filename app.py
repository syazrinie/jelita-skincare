







# JELITA — Malaysian local skincare discovery website
# Run: pip install streamlit pandas
#      streamlit run jelita_website.py

import base64
import io
import json
import os
import re
import sqlite3
from datetime import datetime, time
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="JELITA | Malaysian Skincare Finder",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

PRODUCTS = [
  {
    "brand": "Tatagaltier",
    "product": "Cella Grail Cleansing Gel",
    "category": "Facial Cleansers",
    "ingredients": "Aqua, Sodium PEG-7 Olive Oil Carboxylate, Glycerin, Sodium Lauroyl Methyl Isethionate, Decyl Glucoside, Centella Asiatica Extract, Calendula Officinalis Flower Extract, Cocamidopropyl Betaine, Sodium Methyl Oleoyl Taurate, Squalane (Olive), Opuntia Ficus Indica (Prickly Pear) Stem Extract, Lauryl Glucoside, Coco-Glucoside, Urea, Saccharide Isomerate, Cynanchum Atratum Extract, Chamomilla Recutita (Matricaria) Flower Extract, Phenoxyethanol, Vaccinium Macrocarpon (Cranberry) Extract, Ganoderma Lucidum (Reishi Mushroom) Extract, Citric Acid, Prunus Persica (Peach) Kernel Oil, Sodium Hyaluronate, Idebenone, Hydrolyzed Royal Jelly Protein, Ceramide NP, Ethylhexylglycerin, Hydrogenated Lecithin, Sodium Benzoate, Sucrose Stearate, Polyglyceryl-10 Stearate, Potassium Sorbate.",
    "skin_type": "Dry skin Normal skin Combination skin Sensitive skin, if the formula is tolerated"
  },
  {
    "brand": "Tatagaltier",
    "product": "Cherpaire Cleansing Balm",
    "category": "Facial Cleansers",
    "ingredients": "Triethylhexanoin, Ethylhexyl Palmitate, PEG-20 Glyceryl Triisostearate, Squalane (Olive), Prunus Avium (Sweet Cherry) Seed Oil, Calendula Officinalis Flower Oil, Copernicia Cerifera (Carnauba) Wax, Simmondsia Chinensis (Jojoba) Seed Oil, Hydroxydecyl Ubiquinone (Idebenone), Honey Extract, Tocopheryl Acetate, Lactobacillus/Pumpkin Fruit Ferment Filtrate, Papain.",
    "skin_type": "Normal skin Dry skin Combination skin Oily skin, as a first cleanser if it rinses cleanly"
  },
  {
    "brand": "Tatagaltier",
    "product": "Peach Plump Hydrating Toner",
    "category": "Toner & essences",
    "ingredients": "Aqua, Centella Asiatica Extract, Prunus Cerasus (Cherry) Fruit Extract, Prunus Persica (Peach) Fruit Extract, Panthenol (Provitamin B5), Gluconobacter/Honey Ferment Filtrate, Lactobionic Acid, Hydrolyzed Rhodophycea (Red Algae) Extract, Beta Glucan, Phenoxyethanol, Hydrolyzed Royal Jelly Protein, Sodium Hyaluronate (1.0-1.5 MDa), Hyaluronic Acid (1.0-1.5 MDa), Hydroxypropyltrimonium Hyaluronate, Sodium Hyaluronate Crosspolymer, Sodium Acetylated Hyaluronate, Hydrolyzed Sodium Hyaluronate, Hydrolyzed Hyaluronic Acid, Hyaluronic Acid (0.5-0.7 MDa), Ethylhexylglycerin.",
    "skin_type": "The brand positions it as a lightweight hydrating toner, making it a potential option for normal, dry, and combination skin. Oily and dehydrated skin may also benefit if the texture is lightweight.",
    "ingredient_source": "https://www.watsons.com.my/tatagaltier-peach-plump-hydrating-toner-100ml/p/BP_1021303",
    "ingredient_source_note": "Full INCI listed by Watsons Malaysia"
  },
  {
    "brand": "Tatagaltier",
    "product": "Bulaney Treatment Essence",
    "category": "Toner & essences",
    "ingredients": "Aqua, Centella Asiatica Leaf Extract, Galactomyces Ferment Filtrate, Glycerin, Niacinamide, Allantoin, Phenoxyethanol, Xanthan Gum, Sodium Hyaluronate, Hydrolyzed Royal Jelly Protein, Ethylhexylglycerin.",
    "skin_type": "Oily skin Combination skin Normal skin Acne-prone skin Dehydrated skin"
  },
  {
    "brand": "Tatagaltier",
    "product": "Honey Milky Treatment Essence",
    "category": "Toner & essences",
    "ingredients": "Aqua, Niacinamide, Caprylic/Capric Triglyceride, Glycerin, Hydroxyethyl Acrylate/Sodium Acryloyldimethyl Taurate Copolymer, Galactomyces Ferment Filtrate, Squalane (Olive), Centella Asiatica Extract, Phenoxyethanol, Oryza Sativa (Rice Milk) Extract, Mel (Honey) Extract, Beta Glucan, Panicum Miliaceum (Millet) Seed Extract, Hydrolyzed Wheat Protein, Ethylhexylglycerin, Hydroxydecyl Ubiquinone (Idebenone), Lactobacillus Ferment, Copper Tripeptide-1, Ceramide EOP, Ceramide NS, Ceramide NP, Ceramide AS, Ceramide AP, Hydrogenated Lecithin, Cholesterol, Glyceryl Stearate, 2,3-Butanediol, Sodium Benzoate, Potassium Sorbate.",
    "skin_type": "Normal skin Dry skin Combination skin Dehydrated skin Sensitive skin, if tolerated"
  },
  {
    "brand": "Tatagaltier",
    "product": "Celaney Fortifying Serum",
    "category": "Serums & ampoules",
    "ingredients": "Aqua, Glycerin, Centella Asiatica Extract, Calendula Officinalis Flower Extract, Gluconobacter/Honey Ferment Filtrate, Chamomilla Recutita (Matricaria) Flower Extract, Tranexamic Acid, Ganoderma Lucidum (Reishi Mushroom) Extract, Cynanchum Atratum Extract, Alpha-Arbutin, Allantoin, Phenoxyethanol, Bisabolol, Sodium Polyacrylate Starch, Sodium Hyaluronate, Bis(Tripeptide-1) Copper Acetate, Ethylhexylglycerin, Ceramide EOP, Ceramide NS, Ceramide NP, Ceramide AS, Ceramide AP, Hydrogenated Lecithin, Cholesterol, Glyceryl Stearate, 2,3-Butanediol.",
    "skin_type": "Oily Combination Normal Dry Acne – prone Sensitive"
  },
  {
    "brand": "Tatagaltier",
    "product": "Beca Peptide Hydrating Ampoule",
    "category": "Serums & ampoules",
    "ingredients": "Aqua, Panthenol, Artemisia Vulgaris (Mugwort) Extract, Potassium Azeloyl Diglycinate, Beta Glucan, Phenoxyethanol, Sodium DNA (Extracted from Blueberries, Raspberries, Cranberries), Fructan, Glucose, Fructose, Centella Asiatica Leaf Vesicles, Sucrose, Sodium Hyaluronate (1.0–1.5 MDa), Hyaluronic Acid (1.0–1.5 MDa), Ceramide NP, Copper Tripeptide-1, Hydroxypropyltrimonium Hyaluronate, Sodium Hyaluronate Crosspolymer, Sodium Acetylated Hyaluronate, Hydrolyzed Sodium Hyaluronate, Hydrolyzed Hyaluronic Acid, Sodium Citrate, Potassium Citrate, Hyaluronic Acid (0.5–0.7 MDa), Citric Acid, Ethylhexylglycerin.",
    "skin_type": "Oily Combination Normal Dry Dehydrated Acne – prone Sensitive"
  },
  {
    "brand": "Tatagaltier",
    "product": "Bertine Moisturising Gel Cream",
    "category": "Moisturisers",
    "ingredients": "Aqua, Squalane (Olive), Glycerin, Galactomyces Ferment Filtrate, Centella Asiatica Leaf Extract, Cynanchum Atratum Extract, Vitis Vinifera (Grape) Seed Oil, Sodium Acrylates/Beheneth-25 Methacrylate Crosspolymer, Allantoin, Prunus Avium (Sweet Cherry) Seed Oil, Phenoxyethanol, Hydrogenated Polydecene, Hydroxydecyl Ubiquinone (Idebenone), Sodium Polyacrylate Starch, Lauryl Glucoside, Ethylhexylglycerin, Sodium Hyaluronate, Hydrolyzed Royal Jelly Protein, Ceramide EOP, Ceramide NS, Ceramide NP, Ceramide AS, Ceramide AP, Beta-Glucan, Hydrogenated Lecithin, Cholesterol, Glyceryl Stearate, 2,3-Butanediol.",
    "skin_type": "Normal skin Dry skin Combination skin Dehydrated skin Sensitive skin, if tolerated"
  },
  {
    "brand": "Tatagaltier",
    "product": "Sunny Seamless Sun Shield",
    "category": "Sunscreen",
    "ingredients": "Aqua, Zinc Oxide, C12-15 Alkyl Benzoate, Caprylic/Capric Triglyceride, Glycerin, Phenylbenzimidazole Sulfonic Acid, Methylene Bis-Benzotriazolyl Tetramethylbutylphenol, Diethylamino Hydroxybenzoyl Hexyl Benzoate, Diethylhexyl Butamido Triazone, Sodium Polyacryloyldimethyl Taurate, Centella Asiatica Leaf Extract, Bis-Ethylhexyloxyphenol Methoxyphenyl Triazine, Titanium Dioxide, Triethanolamine, Phenoxyethanol, Hydrogenated Polydecene, Hydroxydecyl Ubiquinone (Idebenone), Trideceth-10, Beta-Glucan, Honey Extract, Ethylhexylglycerin, Citric Acid, Ceramide EOP, Ceramide NS, Ceramide NP, Ceramide AS, Ceramide AP, Hydrogenated Lecithin, Cholesterol, Glyceryl Stearate, 2,3-Butanediol.",
    "skin_type": "Normal skin Combination skin Dry skin Oily skin, depending on how the finish feels Sensitive skin, if tolerated"
  },
  {
    "brand": "Tatagaltier",
    "product": "Copiney Peptide Collagen Mask",
    "category": "Masks & other",
    "ingredients": "Water, Hydrolyzed Collagen, Glycerin, Ceratonia Siliqua (Carob) Gum, Panthenol (Vitamin B5), Hydrolyzed Hyaluronic Acid, Honey Extract, Beta-Glucan, Copper Tripeptide-1, Camellia Sinensis Leaf Extract, Lactococcus Ferment Extract, Butylene Glycol, Pentylene Glycol, Macadamia Ternifolia Seed Oil, Chondrus Crispus, Collagen, Xanthan Gum, Sodium Hyaluronate, Coix Lacryma-Jobi Seed Extract, 1,2-Hexanediol, Glycine, Glutamine, Methionine, Disodium EDTA, Adenosine, Ethylhexylglycerin, Oryza Sativa (Rice) Extract.",
    "skin_type": "Oily Combination Normal Dry Dehydrated Acne – prone Sensitive"
Your file library is full. New files won't be saved to your library, but you can still use them in this chat. To store new files for later, free up space or upgrade your storage.




80%
