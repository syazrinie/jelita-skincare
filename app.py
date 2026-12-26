# SkinKita — Smart Skincare, Proudly Local
# Malaysian local skincare discovery and personalisation platform (Streamlit).
#
# Run locally:
#     python -m pip install -r requirements.txt
#     streamlit run app.py
#
# Secrets: set OPENAI_API_KEY in Streamlit Cloud → App settings → Secrets,
# or as an environment variable. Never hardcode it in this file.

import base64
import html
import io
import json
import os
import re
import time as time_module
from datetime import datetime

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="SkinKita | Smart Skincare, Proudly Local",
    page_icon="✿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# PRODUCT CATALOGUE (source data — do not edit fields here without verifying
# against the brand's official packaging).
# ---------------------------------------------------------------------------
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
    "ingredients": "Not provided in the catalogue",
    "skin_type": "The brand positions it as a lightweight hydrating toner, making it a potential option for normal, dry, and combination skin. Oily and dehydrated skin may also benefit if the texture is lightweight."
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
  },
  {
    "brand": "Nuuha",
    "product": "Mugwort Hydra Bright Gentle Daily Foam Cleanser",
    "category": "Cleansers",
    "ingredients": "Water, Glycerin, Sodium Cocoyl Glycinate, Sodium Lauroyl Glutamate, Betaine, Lauryl Betaine, Butylene Glycol, Propanediol, Camellia Sinensis Leaf Powder, Polyquaternium-39, Allantoin, Pentylene Glycol, Pinus Sylvestris Leaf Extract, Ethylhexylglycerin, Camellia Sinensis Leaf Extract, Caprylyl Glycol, Illicium Verum (Anise) Fruit Extract, 1,2-Hexanediol, Melia Azadirachta Leaf Extract, Disodium EDTA, Hydroxypropyl Starch Phosphate, Sodium Benzoate, Artemisia Princeps Leaf Extract (Mugwort), Glycyrrhiza Glabra (Licorice) Root Extract, Melia Azadirachta Flower Extract, Centella Asiatica Extract, Streptococcus Thermophilus Ferment, Bifida Ferment Lysate, Lactobacillus Ferment Lysate, Brassica Oleracea Capitata (Cabbage) Leaf Extract, Brassica Oleracea Italica (Broccoli) Extract, Solanum Lycopersicum (Tomato) Fruit Extract, Sodium Hyaluronate, Hydrogenated Lecithin, Beta-Glucan, Hydroxypropyltrimonium Hyaluronate, Ceramide NP, Sodium Acetylated Hyaluronate, Hydrolyzed Hyaluronic Acid, Hyaluronic Acid, Sodium Hyaluronate Crosspolymer, Hydrolyzed Sodium Hyaluronate, Potassium Hyaluronate.",
    "skin_type": "Oily Combination Normal Dry Acne – prone Sensitive"
  },
  {
    "brand": "Nuuha",
    "product": "Mulberry Hydra Bright Pro Cleansing Balm",
    "category": "Cleansers",
    "ingredients": "Cetyl Ethylhexanoate, Isopropyl Myristate, PEG-20 Glyceryl Triisostearate, Synthetic Wax, PEG-10 Isostearate, 1,2-Hexanediol, Morus Nigra (Mulberry) Fruit Extract, Glycyrrhiza Glabra (Licorice) Root Extract, Panthenol, Soluble Collagen, Ceramide NP, Sodium Hyaluronate, Hydroxypropyltrimonium Hyaluronate, Sodium Acetylated Hyaluronate, Hydrolyzed Hyaluronic Acid, Hyaluronic Acid, Sodium Hyaluronate Crosspolymer, Hydrolyzed Sodium Hyaluronate, Potassium Hyaluronate, Glycerin, Butylene Glycol, Ethylhexylglycerin, Water.",
    "skin_type": "Oily Combination Normal Dry Acne – prone Sensitive"
  },
  {
    "brand": "Nuuha",
    "product": "6% AHA BHA Gentle Pore & Acne Care Toner",
    "category": "Toners",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Oily skin Combination skin Acne-prone skin Normal skin"
  },
  {
    "brand": "Nuuha",
    "product": "12% AHA BHA Intensive Pore & Acne Control Toner",
    "category": "Toners",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Oily skin Combination skin Acne-prone skin with clogged pores Normal skin that tolerates exfoliating acids"
  },
  {
    "brand": "Nuuha",
    "product": "10X Soothing Complex Hyper Relief Serum",
    "category": "Serums",
    "ingredients": "Panthenol, Camellia Sinensis Leaf Extract, Allantoin, Centella Asiatica Extract, Glycyrrhiza Uralensis (Licorice) Root Extract, Houttuynia Cordata Extract, Ceramide NP, Madecassic Acid, Asiatic Acid, Asiaticoside",
    "skin_type": "Oily Combination Normal Dry Acne – prone Sensitive"
  },
  {
    "brand": "Nuuha",
    "product": "4X Brightening Complex Advanced Glow Serum",
    "category": "Serums",
    "ingredients": "Niacinamide 4%, Acetyl Glucosamine 2%, Arbutin 2%, Licorice Root Extract, Allantoin, Ceramide",
    "skin_type": "Oily Combination Normal Dry Acne – prone Sensitive"
  },
  {
    "brand": "Nuuha",
    "product": "7X Peptide Ultimate Glass Skin Moisturiser",
    "category": "Moisturisers",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Normal skin Dry skin Combination skin Dehydrated skin"
  },
  {
    "brand": "Nuuha",
    "product": "4 in 1 Bright Ultimate Korean Water Mist",
    "category": "Facial Mist",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Normal Dry Combination Dehydrated skin"
  },
  {
    "brand": "Nuuha",
    "product": "Ultra Glow Brightening Serum Sunscreen SPF50+ PA++++",
    "category": "Sunscreen",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Normal Dry Combination"
  },
  {
    "brand": "Nuuha",
    "product": "Pro PDRN Collagen-Peptide Advanced Glass Skin Brightening Hydrogel Mask",
    "category": "Face Masks",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Normal skin Dry skin Dehydrated skin Combination skin"
  },
  {
    "brand": "Ruruberry",
    "product": "Alpha Arbutin Toner",
    "category": "Toners & essences",
    "ingredients": "Contains 1% Alpha-Arbutin, Meadowfoam Seed Oil, Alpha-Glucan Oligosaccharide and Hydroxyacetophenone. The full ingredient list is: Water, Glycerin, Pentylene Glycol, Limnanthes Alba (Meadowfoam) Seed Oil, Alpha-Arbutin, Hydroxyacetophenone, Alpha-Glucan Oligosaccharide and Polyglyceryl-10 Stearate.",
    "skin_type": "All skin types, according to the brand Skin with uneven tone or dark spots Dry or dull-looking skin"
  },
  {
    "brand": "Ruruberry",
    "product": "Niacinamide Essence",
    "category": "Toners & essences",
    "ingredients": "Contains 3% Niacinamide, 2% Sodium PCA, Alpha-Glucan Oligosaccharide and Hydroxyacetophenone.",
    "skin_type": "All skin types, according to the brand Oily or combination skin Skin prone to excess shine, clogged pores or blemishes"
  },
  {
    "brand": "Ruruberry",
    "product": "Mandelic+PHA Daily Liquid",
    "category": "Toners & essences",
    "ingredients": "Contains 5% Mandelic Acid, Gluconolactone (PHA), Ectoin and Superoxide Dismutase (SOD).",
    "skin_type": "All skin types, according to the brand Acne-prone or post-acne skin Skin that finds glycolic acid or BHA difficult to tolerate"
  },
  {
    "brand": "Ruruberry",
    "product": "PHA Daily Liquid Glow",
    "category": "Toners & essences",
    "ingredients": "The brand describes this as a gluconolactone-based PHA liquid, with hydrating and soothing benefits.",
    "skin_type": "Skin looking for gentle exfoliation Dull or rough-textured skin Sensitive skin that may not tolerate stronger exfoliating acids"
  },
  {
    "brand": "Ruruberry",
    "product": "2% Alpha Arbutin",
    "category": "Serums & boosters drops",
    "ingredients": "2% Alpha Arbutin, Acetyl Glucosamine, Aquaxyl™ and Beta-Glucan.",
    "skin_type": "All skin types, according to the brand Skin concerned with dark spots or uneven tone"
  },
  {
    "brand": "Ruruberry",
    "product": "2% BHA Solution",
    "category": "Serums & boosters drops",
    "ingredients": "2% Salicylic Acid, Hydrolyzed Soy Protein, Beta-Glucan and Biosaccharide Gum-1 (Fucogel®)",
    "skin_type": "Oily or acne-prone skin Skin with blackheads, whiteheads or clogged pores Use cautiously if skin is dry or sensitive."
  },
  {
    "brand": "Ruruberry",
    "product": "5% Niacinamide + Zinc",
    "category": "Serums & boosters drops",
    "ingredients": "5% Niacinamide, 1% Zinc PCA and Beta-Glucan.",
    "skin_type": "Oily or combination skin Acne-prone skin Skin needing a lower niacinamide concentration than the 10% version"
  },
  {
    "brand": "Ruruberry",
    "product": "10% Niacinamide + Zinc",
    "category": "Serums & boosters drops",
    "ingredients": "10% Niacinamide and 1% Zinc PCA.",
    "skin_type": "Oily or combination skin Acne-prone or congested skin Skin with excess shine or uneven tone"
  },
  {
    "brand": "Ruruberry",
    "product": "10% Niacinamide + HA",
    "category": "Serums & boosters drops",
    "ingredients": "10% Niacinamide, Hyaluronic Acid, Sodium Ascorbyl Phosphate (Vitamin C), Panthenol (Vitamin B5) and Acetyl Glucosamine.",
    "skin_type": "Oily or acne-prone skin Dry or sensitive skin needing hydration Mature skin concerned with dullness or visible signs of aging"
  },
  {
    "brand": "Ruruberry",
    "product": "6HA Complex",
    "category": "Serums & boosters drops",
    "ingredients": "A complex of six forms of Hyaluronic Acid",
    "skin_type": "Dry or dehydrated skin Normal or combination skin needing hydration Skin with dehydration-related fine lines"
  },
  {
    "brand": "Ruruberry",
    "product": "10% Mandelic Acid",
    "category": "Serums & boosters drops",
    "ingredients": "10% Mandelic Acid",
    "skin_type": "Oily or combination skin Skin with uneven texture, blemishes or pigmentation Introduce gradually; exfoliating acids may irritate sensitive skin."
  },
  {
    "brand": "Ruruberry",
    "product": "18% Mandelic Acid",
    "category": "Serums & boosters drops",
    "ingredients": "18% Mandelic Acid, Soybean Ferment Extract, Bisabolol, Panthenol and Oat Kernel Extract",
    "skin_type": "Oily or combination skin Skin with clogged pores, uneven texture or post-acne marks"
  },
  {
    "brand": "Ruruberry",
    "product": "18% Ethyl Ascorbic Acid",
    "category": "Serums & boosters drops",
    "ingredients": "18% 3-O-Ethyl Ascorbic Acid (Vitamin C), Superoxide Dismutase (SOD), Glutathione and Ferulic Acid",
    "skin_type": "All skin types, according to the brand Dull skin or skin with dark spots and post-acne marks Mature skin concerned with uneven tone or fine lines"
  },
  {
    "brand": "Ruruberry",
    "product": "3% Ectoin + ALA",
    "category": "Serums & boosters drops",
    "ingredients": "% Ectoin, 2% Thioctic Acid (Alpha Lipoic Acid), Ferulic Acid and Natto Extract",
    "skin_type": "Dry or dehydrated skin Sensitive or stressed skin, though the brand cautions against use on irritated or sensitive skin Skin concerned with dullness or uneven texture"
  },
  {
    "brand": "Ruruberry",
    "product": "NPAA Serum",
    "category": "Serums & boosters drops",
    "ingredients": "Key ingredients previously listed for this serum include 5% Niacinamide, Potassium Azeloyl Diglycinate, N-Acetyl Glucosamine and 1% Alpha Arbutin.",
    "skin_type": "Oily or combination skin Skin with blemishes, post-acne marks or uneven tone"
  },
  {
    "brand": "Ruruberry",
    "product": "TURN Networked Brightening System Serum",
    "category": "Serums & boosters drops",
    "ingredients": "A 13.5% networked brightening system",
    "skin_type": "Skin concerned with hyperpigmentation, age spots or melasma Skin with uneven tone"
  },
  {
    "brand": "Ruruberry",
    "product": "Overnight Renewing Daily Crystal-A 0.02%",
    "category": "Serums & boosters drops",
    "ingredients": "0.02% Retinaldehyde",
    "skin_type": "Retinoid beginners Skin concerned with uneven tone, texture or early signs of aging"
  },
  {
    "brand": "Ruruberry",
    "product": "Overnight Renewing Pro Crystal-A 0.05%",
    "category": "Serums & boosters drops",
    "ingredients": "0.05% Retinaldehyde",
    "skin_type": "People already accustomed to retinoids Skin concerned with texture, uneven tone or signs of aging"
  },
  {
    "brand": "Ruruberry",
    "product": "Overnight Renewing Expert Crystal-A 0.10%",
    "category": "Serums & boosters drops",
    "ingredients": "0.10% Retinaldehyde",
    "skin_type": "Experienced retinoid users Skin concerned with texture, uneven tone or signs of aging"
  },
  {
    "brand": "Ruruberry",
    "product": "Niacinamide Gel Cream",
    "category": "Moisturisers and facial oils",
    "ingredients": "Contains 5% Niacinamide, Glycerin, Panthenol, Allantoin, Capryloyl Salicylic Acid (LHA) and Phytosteryl/Octyldodecyl Lauroyl Glutamate, a ceramide-like skin-conditioning ingredient. The published ingredient list also includes Butylene Glycol, Alpha-Glucan Oligosaccharide and Hydroxyacetophenone",
    "skin_type": "All skin types, including sensitive skin, according to the brand Oily or combination skin Skin concerned with excess shine, clogged pores or uneven texture"
  },
  {
    "brand": "Ruruberry",
    "product": "Ceramide Barrier Repair",
    "category": "Moisturisers and facial oils",
    "ingredients": "ontains a Ceramide Complex, Phytosteryl/Octyldodecyl Lauroyl Glutamate, Poria Cocos Sclerotium Extract and Portulaca Oleracea Extract. The brand also describes the formula as containing three essential ceramides, phytosphingosine and cholesterol.",
    "skin_type": "All skin types, including sensitive skin, according to the brand Dry or dehydrated skin Skin with a weakened or stressed moisture barrier Skin needing soothing care after exfoliation"
  },
  {
    "brand": "Ruruberry",
    "product": "100% Squalane Oil",
    "category": "Moisturisers and facial oils",
    "ingredients": "100% Squalane",
    "skin_type": "Dry or dehydrated skin Normal skin Combination skin needing extra moisture"
  },
  {
    "brand": "Ruruberry",
    "product": "Dark Circle Corrector Gel",
    "category": "Eye care",
    "ingredients": "Water, Butylene Glycol, Caffeine, Maltodextrin, Niacinamide, Panthenol, Allantoin, Beta-Glucan, Glycerin, Sodium Hyaluronate, Sodium Polyglutamate and Acetyl Hexapeptide-8, along with the formula’s thickeners and preservatives.",
    "skin_type": "All skin types, including sensitive/reactive skin, according to the brand Under-eye area with puffiness or dehydration Skin concerned with the appearance of dark circles or expression lines"
  },
  {
    "brand": "Ruruberry",
    "product": "CPEP Eye Cream",
    "category": "Eye care",
    "ingredients": "The brand highlights Ceramides as key ingredients to support the skin barrier.",
    "skin_type": "Dry or dehydrated under-eye skin Skin concerned with the appearance of fine lines or loss of firmness Skin needing richer, nourishing eye care"
  },
  {
    "brand": "Ruruberry",
    "product": "Ectoshield Sunscreen SPF50 PA++++",
    "category": "Sunscreen",
    "ingredients": "UV filters include Ethylhexyl Methoxycinnamate, Ethylhexyl Salicylate, Homosalate, Diethylamino Hydroxybenzoyl Hexyl Benzoate, Octocrylene and Titanium Dioxide (nano). Other notable ingredients include Niacinamide, Ectoin, Bacillus/Soybean Ferment Extract, and Sunflower, Camellia Japonica and Jojoba seed oils.",
    "skin_type": "All skin types, according to the brand Sensitive or easily stressed skin Dehydrated or barrier-compromised skin Oily or combination skin seeking a lightweight sunscreen"
  },
  {
    "brand": "The Raw",
    "product": "Rough & Bumpy Ceramides Cleanser",
    "category": "Cleansers & cleansing products",
    "ingredients": "Minimal salicylic acid, five essential ceramides, fatty acids, cholesterol, niacinamide, hyaluronic acid and vitamin B5.",
    "skin_type": "Oily or acne-prone skin Skin with rough texture or clogged pores Skin needing barrier support while exfoliating"
  },
  {
    "brand": "The Raw",
    "product": "Dry & Bumpy Ceramides Cleanser",
    "category": "Cleansers & cleansing products",
    "ingredients": "Gluconolactone (PHA), bromelain, PENTAVITIN®, 12 essential ceramides, prebiotics and probiotics.",
    "skin_type": "Dry or combination skin Dehydrated skin with rough texture"
  },
  {
    "brand": "The Raw",
    "product": "Hydrating Ceramides Cleanser",
    "category": "Cleansers & cleansing products",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "The Raw",
    "product": "Acne Ceramides Cleanser",
    "category": "Cleansers & cleansing products",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "The Raw",
    "product": "Cleansing Balm",
    "category": "Cleansers & cleansing products",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "The Raw",
    "product": "Micellar Pad",
    "category": "Cleansers & cleansing products",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "The Raw",
    "product": "Niacinamide 5% Serum",
    "category": "Serums & treatments",
    "ingredients": "5% Niacinamide, 0.7% Glycolic Acid and 0.3% Salicylic Acid, with green tea, Centella asiatica, willow bark extract and a pear-juice ferment probiotic.",
    "skin_type": "Oily or combination skin Acne-prone or congested skin Skin with visible pores or post-acne marks"
  },
  {
    "brand": "The Raw",
    "product": "Arbutin 2% Serum",
    "category": "Serums & treatments",
    "ingredients": "2% Arbutin, 5% Niacinamide, glutathione, provitamin B5 and hyaluronic acid.",
    "skin_type": "All skin types, according to the brand Skin with dark spots or uneven tone"
  },
  {
    "brand": "The Raw",
    "product": "Alpha Arbutin 2% Serum ProCare+",
    "category": "Serums & treatments",
    "ingredients": "The brand highlights 2% Alpha Arbutin, 5% Niacinamide, glutathione, provitamin B5 and hyaluronic acid.",
    "skin_type": "Skin concerned with dark spots or dullness"
  },
  {
    "brand": "The Raw",
    "product": "Strong Barrier Serum",
    "category": "Serums & treatments",
    "ingredients": "The brand highlights five essential ceramides, 5% Niacinamide, squalane, cholesterol, natural moisturising factors (NMFs), prebiotic, Centella asiatica, hyaluronic acid and panthenol.",
    "skin_type": "Dry or dehydrated skin Skin with a weakened moisture barrier Sensitive or easily stressed skin"
  },
  {
    "brand": "The Raw",
    "product": "Strong Barrier Serum ProCare+",
    "category": "Serums & treatments",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dry or dehydrated skin Skin needing barrier support"
  },
  {
    "brand": "The Raw",
    "product": "Niacinamide 5% + SA Serum ProCare+",
    "category": "Serums & treatments",
    "ingredients": "The brand highlights 5% Niacinamide, encapsulated Salicylic Acid 0.5%, Succinic Acid 1%, Green Tea Extract 3%, prebiotics and probiotics.",
    "skin_type": "Oily or acne-prone skin Skin with clogged pores, blackheads or whiteheads Skin with rough texture"
  },
  {
    "brand": "The Raw",
    "product": "Ethylated Ascorbic Acid 20% Serum",
    "category": "Serums & treatments",
    "ingredients": "20% Ethylated Ascorbic Acid (Vitamin C), 2% Vitamin E, 1% Niacinamide and 0.5% Ferulic Acid, with licorice and edelweiss extracts.",
    "skin_type": "Skin with dullness or uneven tone Skin concerned with dark spots or signs of aging"
  },
  {
    "brand": "The Raw",
    "product": "Daily Ceramides Gel Moisturiser",
    "category": "Moisturisers",
    "ingredients": "Panthenol, glycerin, seven types of ceramides, fatty acids and natural moisturising factors (NMFs).",
    "skin_type": "All skin types, especially oily or combination skin Dehydrated skin Skin needing lightweight barrier support"
  },
  {
    "brand": "The Raw",
    "product": "Daily Ceramides Cream Moisturiser",
    "category": "Moisturisers",
    "ingredients": "Natural moisturising factors (NMFs), hyaluronic acids, squalane, jojoba oil, shea butter, seven ceramides, essential fatty acids and cholesterol.",
    "skin_type": "Dry or dehydrated skin Normal to combination skin needing richer moisture Skin needing barrier support"
  },
  {
    "brand": "The Raw",
    "product": "Cera-Shield Chemical Sunscreen",
    "category": "Sunscreens & sun products",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "The Raw",
    "product": "Aqua Cera-Tinted Sunscreen SPF 50+ PA++++",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "The Raw",
    "product": "Physical Sunscreen SPF 50+",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "The Raw",
    "product": "SunDation® Sun Cushion Foundation",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Beauty Facial Cleanser",
    "category": "Cleansers",
    "ingredients": "Virgin coconut oil and olive oil are highlighted by the brand. A published ingredient list also includes Aqua, Decyl Glucoside, Cocamidopropyl Betaine, Coco-Glucoside, Glyceryl Oleate, Sodium Hyaluronate and Sakura leaf extract.",
    "skin_type": "All skin types, including sensitive skin, according to the brand Dry or acne-prone skin, according to product information"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Low pH Milky Cleanser",
    "category": "Cleansers",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Pure & Gentle Facial Cleanser",
    "category": "Cleansers",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Travel Facial Cleanser",
    "category": "Cleansers",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Beauty Face Scrub",
    "category": "Exfoliator",
    "ingredients": "A published list includes Cellulose Acetate exfoliating beads, Salicylic Acid, Aloe Vera, Green Tea, Centella asiatica and Sakura leaf extract, along with cleansing ingredients and fragrance.",
    "skin_type": "Normal or oily skin Skin with rough texture Use cautiously if you have sensitive, irritated or acne-inflamed skin"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Travel Face Scrub",
    "category": "Exfoliator",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Beauty Rejuvenating Toner",
    "category": "Toners",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Clarifying Toner",
    "category": "Toners",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Beauty Advanced Serum",
    "category": "Serums",
    "ingredients": "Arbutin, Acetyl Tyrosine, Saxifraga Sarmentosa Extract, Aminopropyl Ascorbyl Phosphate, Scutellaria Baicalensis Root Extract, Glutathione, Aloe Vera, Sakura leaf extract and Hyaluronic Acid are listed in a published formula. It also contains fragrance.",
    "skin_type": "All skin types, according to product information Skin concerned with acne marks or uneven tone Patch test if sensitive to fragrance"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Travel Advanced Serum",
    "category": "Serums",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Serum Mist",
    "category": "Serums",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Shine Serum",
    "category": "Serums",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Beauty All-Day Moisturizer",
    "category": "Moisturisers",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Travel AllDay Moisturizer",
    "category": "Moisturisers",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Hydra Peptide Glow Moisturizer",
    "category": "Moisturisers",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Brightening Treatment Cream",
    "category": "Moisturisers",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Beauty Hydrating Sunscreen / Sunscreen",
    "category": "Sunscreen",
    "ingredients": "The brand highlights UV filters, Aloe Vera, Sodium Hyaluronate and Chamomile.",
    "skin_type": "All skin types, according to the brand’s general guidance Skin needing hydration and soothing care"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Glowshield Tinted Sunscreen",
    "category": "Sunscreen",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Bougas Beauty",
    "product": "Bougas Tinted Sunscreen SPF50 PA+++",
    "category": "Sunscreen",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "Brighten Up Niacin-Gluta Cleansing Foam Brighten Up Niacin-Gluta Bright Toner Brighten Up Niacin-Gluta Luminous Serum Brighten Up Niacin-Gluta Capsule Essence Brighten Up Niacin-Gluta Luminous Cream",
    "category": "Brighten Up Niacin-Gluta",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "CI-CARE Cleanser",
    "category": "CI – CARE",
    "ingredients": "Centella Asiatica ferment filtrate, Glycerin and Panthenol, with mild cleansing agents.",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "CI-CARE Capsule Serum",
    "category": "CI – CARE",
    "ingredients": "Centella Asiatica ferment filtrate, Panthenol, Allantoin, Glycerin and soothing plant/ferment extracts.",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "CI-CARE Face Cream",
    "category": "CI – CARE",
    "ingredients": "Centella Asiatica ferment filtrate, Panthenol, Allantoin, Shea Butter, Glycerin and Sodium Hyaluronate, with emollients and barrier-supporting ingredients.",
    "skin_type": "Sensitive skin, according to Watsons’ product listing Dry or dull skin needing richer moisture"
  },
  {
    "brand": "Pure Beauty",
    "product": "CeraMOIST Cleansing Foam",
    "category": "Other Pure Beauty products and lines",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "Urban Shield Brighten Up skincare series",
    "category": "Other Pure Beauty products and lines",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "Bye Bye Pores Toner",
    "category": "PINK by Pure Beauty",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "So Glow Pudding Cream",
    "category": "PINK by Pure Beauty",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "So Glow Cleansing Cream",
    "category": "PINK by Pure Beauty",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "So Glow Peeling Toner",
    "category": "PINK by Pure Beauty",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "So Glow Intensive Serum",
    "category": "PINK by Pure Beauty",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "Peachy Glow Pudding Cream",
    "category": "PINK by Pure Beauty",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "Peachy Glow Cleansing Foam",
    "category": "PINK by Pure Beauty",
    "ingredients": "Peach Water and Niacinamide are highlighted in the Peachy Glow range",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "Peachy Glow Glowy Pad",
    "category": "PINK by Pure Beauty",
    "ingredients": "Peach Water and Niacinamide are highlighted in the range",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "Brighten Up Sun Lotion SPF50 PA++++",
    "category": "Sunscreens and sun products",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "Brighten Up Niacin-Gluta Sun Protection Lotion SPF50",
    "category": "Sunscreens and sun products",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "Cooling Sun Cushion SPF50+ PA++++",
    "category": "Sunscreens and sun products",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "Pink by Pure Beauty Sunscreen / Sun Protection products",
    "category": "Sunscreens and sun products",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "Pomegranate Hydro Glow Makeup Remover Wipes",
    "category": "Cleansing and makeup-removal products",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "Mask to Cleanser",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "Peeling Solution",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "Cleansing Oil",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Pure Beauty",
    "product": "Cleansing Balm",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Ainaa Beauty",
    "product": "AINAA Cleanser",
    "category": "Cleanser",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Ainaa Beauty",
    "product": "AINAA Cleansing Balm",
    "category": "Cleanser",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Ainaa Beauty",
    "product": "AINAA Scrub Mask",
    "category": "Scrub",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Ainaa Beauty",
    "product": "AINAA Serum",
    "category": "Serum",
    "ingredients": "The current formula highlights Chamomile 0.5%, Cucumber 0.5%, Allantoin 0.2%, Aloe Vera 0.5% and Silanediol Salicylate 1.6% for calming; Glycerin 3%, Propanediol 2% and Sodium Hyaluronate 0.2% for hydration; Niacinamide 3% for barrier support; and Niacinamide 3%, N-Acetyl Glucosamine 2% and Licorice Root Extract 0.5% for brightening.",
    "skin_type": "Acne-prone or breakout-prone skin Dehydrated skin Skin concerned with post-breakout marks or uneven tone"
  },
  {
    "brand": "Ainaa Beauty",
    "product": "AINAA Moisturizer / Avocado Hydra Booster Moisturizer",
    "category": "Moisturisers",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Ainaa Beauty",
    "product": "AINAA Sunscreen",
    "category": "Sunscreen",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Niacinamide Salicylic Acid Soothing Cream Cleanser",
    "category": "Cleansers",
    "ingredients": "Niacinamide and Salicylic Acid",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Natural Glow & Revive Facial Cleanser",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Natural Balance & Treat Facial Cleanser",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Natural Hydrate & Nourish Facial Cleanser",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Vitamin E Creamy Foam Cleanser",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Glow-C Brightening Cleansing Foam",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Glow-C Detox Cleansing Gel",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Tea Tree Oil AcneCare cleanser",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Micellar Gel 4-in-1 Soothe & Hydrate",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Micellar makeup remover products",
    "category": "Makeup removers",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Glow-C Radiance Toning Essence 500mg",
    "category": "Toners and toner pads",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Rose Water Toner products",
    "category": "Toners and toner pads",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "GlowRevive BioPeel+ Clear Pad",
    "category": "Toners and toner pads",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "PoreFix Repair BioPeel+ Clear Pad",
    "category": "Toners and toner pads",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Niacinamide Toner Pads",
    "category": "Toners and toner pads",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Niacinamide Salicylic Acid 28 Days Boosting Serum",
    "category": "Serums",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Niacinamide Hydra Bright Serum",
    "category": "Serums",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Hyaluronic Acid Essential Hydrating Serum",
    "category": "Serums",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Glow-C Super Boosting Serum 10% (Vitamin C + ActivCare)",
    "category": "Serums",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Luminous A Reverse Aging Elixir",
    "category": "Serums",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Luminous A Dark Spot Corrector Emulsion",
    "category": "Serums",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Tea Tree Oil AcneCare Gel Serum Moisturiser",
    "category": "Serums",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Niacinamide Salicylic Acid ZeroBumps Gel Serum Moisturiser",
    "category": "Serums",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Hyaluronic Acid FrostRenew Gel Serum Moisturiser",
    "category": "Serums",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Niacinamide Salicylic Acid Balancing Gel-Cream Moisturiser",
    "category": "Moisturisers and creams",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Hyaluronic Acid All-Day Hydrating Moisturiser",
    "category": "Moisturisers and creams",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Niacinamide Salicylic Acid Lightening Day Cream SPF50",
    "category": "Moisturisers and creams",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Luminous A Youth Freeze Serum Cream",
    "category": "Moisturisers and creams",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Vitamin E Moisturising Cream 1,000 I.U.",
    "category": "Moisturisers and creams",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Vitamin E Intensive Moisturising Cream 3,000 I.U.",
    "category": "Moisturisers and creams",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Glow-C Brightening UV Shield",
    "category": "Sunscreen",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cosmoderm",
    "product": "Luminous A Day Cream SPF50 PA+++",
    "category": "Sunscreen",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Safi",
    "product": "Triple CICA Active & Advanced Ceramide Gel Cleanser",
    "category": "SAFI DERMASAFE",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Sensitive skin Skin needing gentle cleansing and barrier support"
  },
  {
    "brand": "Safi",
    "product": "Triple CICA Active & Advanced Ceramide Essence Toner",
    "category": "SAFI DERMASAFE",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Sensitive skin Dry or dehydrated skin needing barrier support"
  },
  {
    "brand": "Safi",
    "product": "Triple 5% Niacinamide, CICA Active & Advanced Ceramide Premium Serum Ampoule",
    "category": "SAFI DERMASAFE",
    "ingredients": "5% Niacinamide, CICA and advanced ceramides.",
    "skin_type": "Sensitive or combination skin Skin concerned with uneven tone and barrier support"
  },
  {
    "brand": "Safi",
    "product": "Triple CICA Active & Advanced Ceramide Gel Moisturiser",
    "category": "SAFI DERMASAFE",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Sensitive skin Normal, combination or dehydrated skin"
  },
  {
    "brand": "Safi",
    "product": "Hydrating Water Cleanser",
    "category": "SAFI Hydra Glow",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dehydrated or dry skin"
  },
  {
    "brand": "Safi",
    "product": "Hydrating Toning Essence",
    "category": "SAFI Hydra Glow",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dehydrated skin Skin needing an extra hydration step"
  },
  {
    "brand": "Safi",
    "product": "Hydrating Water Bank Serum",
    "category": "SAFI Hydra Glow",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dehydrated skin Normal or combination skin needing hydration"
  },
  {
    "brand": "Safi",
    "product": "Hydrating Water Drop Moisturiser",
    "category": "SAFI Hydra Glow",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dehydrated skin Normal or combination skin"
  },
  {
    "brand": "Safi",
    "product": "Hydrating Water Lock Mist",
    "category": "SAFI Hydra Glow",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dehydrated skin Skin needing a refreshing hydration boost"
  },
  {
    "brand": "Safi",
    "product": "HA3 Hyaluronic Acid & Fermented Rice Extract Hydrating Water Cleanser",
    "category": "SAFI Hydra Glow",
    "ingredients": "HA3 (hyaluronic acid complex) and fermented rice extract",
    "skin_type": "Dry or dehydrated skin"
  },
  {
    "brand": "Safi",
    "product": "Hydralight Glycerin & Hyaluronic Acid Oil-Free Serum",
    "category": "SAFI Hydra Glow",
    "ingredients": "Glycerin and hyaluronic acid.",
    "skin_type": "Oily or combination skin Dehydrated skin"
  },
  {
    "brand": "Safi",
    "product": "Hydralight Glycerin & Hyaluronic Acid Oil-Free Gel Moisturiser",
    "category": "SAFI Hydra Glow",
    "ingredients": "Glycerin and hyaluronic acid.",
    "skin_type": "Oily or combination skin Dehydrated skin"
  },
  {
    "brand": "Safi",
    "product": "Clarifying 2-in-1 Cleanser",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Oily or acne-prone skin"
  },
  {
    "brand": "Safi",
    "product": "Whipped Foam Sebum Cleanser",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Oily skin Skin prone to excess sebum"
  },
  {
    "brand": "Safi",
    "product": "Soothing Gel Moisturiser",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Oily or acne-prone skin"
  },
  {
    "brand": "Safi",
    "product": "Instant Spot Corrector",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Blemish-prone skin"
  },
  {
    "brand": "Safi",
    "product": "Sebum Control Fluid",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Oily or combination skin"
  },
  {
    "brand": "Safi",
    "product": "Perfect White Acne Care 2-in-1 Gel Cleanser",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Oily or acne-prone skin"
  },
  {
    "brand": "Safi",
    "product": "Perfect White Acne Care Brightening Foam Cleanser",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Oily or acne-prone skin"
  },
  {
    "brand": "Safi",
    "product": "Perfect White Acne Care Brightening Gel Moisturiser",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Oily or acne-prone skin"
  },
  {
    "brand": "Safi",
    "product": "Perfect White Acne Care Spot Treatment Gel",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Blemish-prone skin"
  },
  {
    "brand": "Safi",
    "product": "SAFI Perfect White",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Skin concerned with dullness or uneven tone"
  },
  {
    "brand": "Safi",
    "product": "3X Brightening Whipped Foam Cleanser",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Normal or combination skin"
  },
  {
    "brand": "Safi",
    "product": "3X Brightening Toner",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Skin concerned with dullness or uneven tone"
  },
  {
    "brand": "Safi",
    "product": "3X Brightening Hyaluron Serum",
    "category": "SAFI Acne Solutions",
    "ingredients": "Hyaluron (hyaluronic acid) is highlighted",
    "skin_type": "Dehydrated skin Skin concerned with dullness"
  },
  {
    "brand": "Safi",
    "product": "3X Serum Infused Gentle Cleanser",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Safi",
    "product": "3X Brightening 2-in-1 Cleanser",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Skin concerned with dullness or uneven tone"
  },
  {
    "brand": "Safi",
    "product": "3X Serum Light Cream SPF36 PA++",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Skin concerned with dullness"
  },
  {
    "brand": "Safi",
    "product": "3X Serum Gel Cream Moisturiser",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Normal or combination skin"
  },
  {
    "brand": "Safi",
    "product": "3X Anti Dark Spot Serum Ampoule",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Skin concerned with dark spots or uneven tone"
  },
  {
    "brand": "Safi",
    "product": "3X Advance Watery Light Serum Sunscreen",
    "category": "SAFI Acne Solutions",
    "ingredients": "Full UV-filter",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold Milk Gel Cleanser",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold Hydrating Gel Cleanser",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dehydrated skin"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold Brightening Foam Cleanser",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Skin concerned with dullness"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold Whipped Foam Cleanser",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold 24K Gold Serum Cleanser",
    "category": "SAFI Acne Solutions",
    "ingredients": "24K gold is highlighted in the product name",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold Toner",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold PDRN Booster Repair Serum",
    "category": "SAFI Acne Solutions",
    "ingredients": "PDRN is highlighted",
    "skin_type": "Skin needing repair or hydration"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold Brightening C Serum Elixir",
    "category": "SAFI Acne Solutions",
    "ingredients": "Vitamin C is highlighted",
    "skin_type": "Skin concerned with dullness or uneven tone"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold Advance Face and Eye Ampoule",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold Beauty Miracle Oil",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold CycloPeptide Water Elixir",
    "category": "SAFI Acne Solutions",
    "ingredients": "CycloPeptide is highlighted",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold Day Cream SPF50+",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold Treatment Night Cream",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold Serum Moisturiser",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold CC Cream SPF50",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold Concealing Beauty Cream",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold 8X Ceramide Repair Serum Gel Cream",
    "category": "SAFI Acne Solutions",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dry or dehydrated skin Skin needing barrier support"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold Retinol Skin Repairing Serum Moisturiser",
    "category": "SAFI Acne Solutions",
    "ingredients": "Retinol is highlighted",
    "skin_type": "Retinol-tolerant skin concerned with visible signs of aging"
  },
  {
    "brand": "Safi",
    "product": "Youth Gold Retinol Triple Shield Sunscreen SPF50+ PA++++",
    "category": "SAFI Acne Solutions",
    "ingredients": "Retinol is highlighted",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Safi",
    "product": "Glycolic Glow Foam Cleanser",
    "category": "SAFI Acne Solutions",
    "ingredients": "Glycolic Acid is highlighted by the range name",
    "skin_type": "Skin concerned with rough texture or dullness Sensitive skin should introduce exfoliating products cautiously"
  },
  {
    "brand": "Safi",
    "product": "Glycolic Glow Toner",
    "category": "SAFI Acne Solutions",
    "ingredients": "Glycolic Acid is highlighted by the range name",
    "skin_type": "Skin concerned with rough texture or dullness Sensitive skin should introduce exfoliating products cautiously"
  },
  {
    "brand": "Kaymaan",
    "product": "CoalBerry Cleanser",
    "category": "Cleansers & makeup removal",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Oily or combination skin Skin concerned with excess oil or congestion"
  },
  {
    "brand": "Kaymaan",
    "product": "CoalFace Soap",
    "category": "Cleansers & makeup removal",
    "ingredients": "Activated charcoal and honey",
    "skin_type": "Oily or combination skin Skin that prefers a cleansing bar"
  },
  {
    "brand": "Kaymaan",
    "product": "Skintella Cleansing Sherbet",
    "category": "Cleansers & makeup removal",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Intended as a makeup/sunscreen-removing cleanser"
  },
  {
    "brand": "Kaymaan",
    "product": "Melonfresh Micellar Water",
    "category": "Cleansers & makeup removal",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Kaymaan",
    "product": "Rosa Glow Treatment Essence",
    "category": "Toners & essences",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dull or dehydrated skin"
  },
  {
    "brand": "Kaymaan",
    "product": "HoneyGlo Nourishing Essence",
    "category": "Toners & essences",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dry or dehydrated skin"
  },
  {
    "brand": "Kaymaan",
    "product": "HyaluMelon Mist Toner",
    "category": "Toners & essences",
    "ingredients": "Hyaluronic acid",
    "skin_type": "Dehydrated skin Normal or combination skin needing a hydration boost"
  },
  {
    "brand": "Kaymaan",
    "product": "BluMarine Hydrating Ampoule",
    "category": "Serums & ampoules",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dehydrated skin"
  },
  {
    "brand": "Kaymaan",
    "product": "BluMarine Refining Serum",
    "category": "Serums & ampoules",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Skin concerned with texture or pores"
  },
  {
    "brand": "Kaymaan",
    "product": "Skintella Repairing Serum",
    "category": "Serums & ampoules",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Skin needing soothing or repair"
  },
  {
    "brand": "Kaymaan",
    "product": "Skintella Moisturizing Gel",
    "category": "Moisturisers",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Oily or combination skin Skin needing lightweight moisture"
  },
  {
    "brand": "Kaymaan",
    "product": "BluMarine Moisturizing Cream",
    "category": "Moisturisers",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dry or dehydrated skin"
  },
  {
    "brand": "Kaymaan",
    "product": "HoneyGlo Facial Exfoliant",
    "category": "Exfoliant & sunscreen",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Skin concerned with rough texture"
  },
  {
    "brand": "Kaymaan",
    "product": "Suntella UV Milk SPF50+ PA++++",
    "category": "Exfoliant & sunscreen",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Kaymaan",
    "product": "BluMarine Invisible Sunstick SPF50+ PA++++",
    "category": "Exfoliant & sunscreen",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Daughters of Malaya",
    "product": "Blemish-Free Jelly Cleanser",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Blemish-prone skin"
  },
  {
    "brand": "Daughters of Malaya",
    "product": "Post-Breakout Recovery Serum",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Skin with post-breakout marks"
  },
  {
    "brand": "Daughters of Malaya",
    "product": "Sulfur Spot Drying Lotion",
    "category": "Not specified",
    "ingredients": "Sulfur is the featured ingredient",
    "skin_type": "Oily or blemish-prone skin Targeted use on individual spots"
  },
  {
    "brand": "Daughters of Malaya",
    "product": "Summertime Ceramide Liquid Moisturizer",
    "category": "Not specified",
    "ingredients": "Ceramides are highlighted",
    "skin_type": "Dry or dehydrated skin Skin needing barrier support"
  },
  {
    "brand": "Daughters of Malaya",
    "product": "Smooth Day Ahead™ Zero Cast Sunscreen SPF50 PA++++",
    "category": "Not specified",
    "ingredients": "UV filters include Ethylhexyl Methoxycinnamate, Diethylamino Hydroxybenzoyl Hexyl Benzoate, Ethylhexyl Triazone and Butyl Methoxydibenzoylmethane, with Zinc Oxide and Titanium Dioxide. It also contains Galactomyces Ferment Filtrate, Licorice Root Extract, Inulin, Chamomile and Hyaluronic Acid.",
    "skin_type": "All skin types, including acne-prone skin"
  },
  {
    "brand": "Daughters of Malaya",
    "product": "SCLM Pocket Size 50ml",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cuura",
    "product": "Detox Cleanser",
    "category": "Cleansers",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "All skin types"
  },
  {
    "brand": "Cuura",
    "product": "Dew Drops Brightening Essence",
    "category": "Spotless Ultra Serum – Dark Spot & Uneven Tone Corrector",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dull or dehydrated skin"
  },
  {
    "brand": "Cuura",
    "product": "Glass Skin Exfoliating Toner",
    "category": "Spotless Ultra Serum – Dark Spot & Uneven Tone Corrector",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Skin concerned with rough texture or visible pores Use cautiously if sensitive"
  },
  {
    "brand": "Cuura",
    "product": "Jeju Glow Mineral Hydrating Mist",
    "category": "Spotless Ultra Serum – Dark Spot & Uneven Tone Corrector",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dehydrated skin Skin needing a refreshing hydration step"
  },
  {
    "brand": "Cuura",
    "product": "Spotless Ultra Serum – Dark Spot & Uneven Tone Corrector",
    "category": "Serums & treatments",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Skin concerned with dark spots or uneven tone"
  },
  {
    "brand": "Cuura",
    "product": "Hydra Boost Hydrating Serum",
    "category": "Serums & treatments",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dehydrated skin Normal or combination skin"
  },
  {
    "brand": "Cuura",
    "product": "Vitamin Potion Hydrating & Brightening Serum",
    "category": "Serums & treatments",
    "ingredients": "Sodium Hyaluronate, Niacinamide, Squalane, Rosehip Seed Oil, Rice Bran Oil and several forms of Hyaluronic Acid, alongside other emollients and antioxidants.",
    "skin_type": "All skin types, according to the product listing Dull or dehydrated skin Skin needing barrier support"
  },
  {
    "brand": "Cuura",
    "product": "Bye Bye Breakout Acne Serum",
    "category": "Serums & treatments",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Acne-prone or congested skin"
  },
  {
    "brand": "Cuura",
    "product": "On the Spot Acne Treatment Gel",
    "category": "Serums & treatments",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Blemish-prone skin"
  },
  {
    "brand": "Cuura",
    "product": "Aqua Boost Barrier Repair Moisturizer",
    "category": "Moisturisers & masks",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dry or dehydrated skin Skin needing barrier support"
  },
  {
    "brand": "Cuura",
    "product": "Brightening Sleeping Mask",
    "category": "Moisturisers & masks",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dull or dehydrated skin"
  },
  {
    "brand": "Cuura",
    "product": "Pure Beauty Oil Serum",
    "category": "Moisturisers & masks",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dry or dehydrated skin"
  },
  {
    "brand": "Cuura",
    "product": "Brightening Sunscreen SPF50+ PA++++",
    "category": "Sunscreens",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cuura",
    "product": "Glow Defense Tone Up SPF50+ PA++++",
    "category": "Sunscreens",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cuura",
    "product": "Tinted Glow SPF50+ PA++++",
    "category": "Sunscreens",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cuura",
    "product": "Reapply+ SPF50+ PA++++ UV Mist",
    "category": "Sunscreens",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Cuura",
    "product": "Brightening Eye Gel",
    "category": "Sunscreens",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Under-eye area concerned with dark circles or puffiness"
  },
  {
    "brand": "Chuck's",
    "product": "Off-Duty Rice Cleansing Balm",
    "category": "Not specified",
    "ingredients": "Rice extract is highlighted",
    "skin_type": "Makeup or sunscreen wearers Exact skin-type guidance not verified"
  },
  {
    "brand": "Chuck's",
    "product": "Thank You Gentle Oat Cleanser",
    "category": "Not specified",
    "ingredients": "Colloidal oat extract is highlighted",
    "skin_type": "Sensitive or dry skin"
  },
  {
    "brand": "Chuck's",
    "product": "Get Set Serum Moisturiser",
    "category": "Not specified",
    "ingredients": "51% Kale Extract and eight forms of Hyaluronic Acid, with Glycerin, Betaine, Allantoin, Mango Seed Butter and other moisturising ingredients.",
    "skin_type": "All skin types, according to the brand Dehydrated skin Oily skin may use it as a moisturiser; dry skin may use it as a serum under cream"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Cactus Calming Milk Cleanser",
    "category": "Cleansers",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dry skin"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Cactus Gentle Jelly Cleanser",
    "category": "Cleansers",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Oily skin"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Matcha Supergrain Pack Cleanser",
    "category": "Cleansers",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Bright Me Up Vitamin Mist",
    "category": "Toners & essences",
    "ingredients": "A 5-Fruit AHA Complex is highlighted.",
    "skin_type": "Dull-looking skin Skin concerned with uneven tone"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Bright Me Up Vitamin Jelly Mist",
    "category": "Toners & essences",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Peony Dewy Brightening Essence",
    "category": "Toners & essences",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dull skin"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Vitamin Glow Super Serum",
    "category": "Serums",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dull or uneven-looking skin"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Hyaluronic Boost Super Serum",
    "category": "Serums",
    "ingredients": "Hyaluronic Acid is highlighted",
    "skin_type": "Dehydrated skin"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Cica Calming Super Serum",
    "category": "Serums",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dry or sensitive skin; supports moisture-barrier care"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Matcha Supergrain Bubble Serum",
    "category": "Serums",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Snowmeric Hydra-Boost Brightening Serum",
    "category": "Serums",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dull or dehydrated skin"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Bakuchiol Skydew Cloud Moisturizer",
    "category": "Moisturisers",
    "ingredients": "Encapsulated Bakuchiol is highlighted",
    "skin_type": "Sensitive skin, according to the product description Skin concerned with texture"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Peony Renewal Soft Cream",
    "category": "Moisturisers",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dry skin or uneven skin tone"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Cooling Clarity Emulsion",
    "category": "Moisturisers",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Blemish-prone skin"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Cica Calming Moisture Mask",
    "category": "Masks & eye care",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Skin needing hydration and soothing"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Hydra Collagen Mask (Repair + Renew)",
    "category": "Masks & eye care",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dry skin or skin needing moisture"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Hydra Collagen Mask (Brighten + Smooth)",
    "category": "Masks & eye care",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Skin concerned with dullness or texture"
  },
  {
    "brand": "Lumi Skincare",
    "product": "PDRN Peptide Intense Repair Moisture Mask",
    "category": "Masks & eye care",
    "ingredients": "PDRN and peptides are highlighted",
    "skin_type": "Dry skin Skin concerned with fine lines"
  },
  {
    "brand": "Lumi Skincare",
    "product": "PDRN Collagen Lifting Mask",
    "category": "Masks & eye care",
    "ingredients": "PDRN and collagen are highlighted",
    "skin_type": "Skin concerned with loss of plumpness or firmness"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Multi-Peptide Reviving Hydrogel Eye Mask",
    "category": "Masks & eye care",
    "ingredients": "Peptides are highlighted",
    "skin_type": "Tired-looking under-eye skin Skin concerned with fine lines"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Avocado Nourishing Hydrogel Eye Mask",
    "category": "Masks & eye care",
    "ingredients": "Avocado is highlighted",
    "skin_type": "Dry or tired-looking under-eye skin"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Peony Revival Eye Serum",
    "category": "Masks & eye care",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Vitamin Glow Mineral Sunscreen SPF50 PA++++",
    "category": "Sunscreens",
    "ingredients": "Mineral UV filters are indicated by the product name",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Lumi Skincare",
    "product": "Vitamin Glow Tinted Mineral Sunscreen SPF50 PA++++",
    "category": "Sunscreens",
    "ingredients": "Mineral UV filters are indicated by the product name",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Yellow Skincare",
    "product": "Blumé Bright Toner Mist",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dull or uneven-looking skin Skin with post-acne marks, according to the product description"
  },
  {
    "brand": "Yellow Skincare",
    "product": "Snowmeric Hydra-Boost Brightening Serum",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Skin needing brightening, hydration or soothing"
  },
  {
    "brand": "Yellow Skincare",
    "product": "Cynara Supple Plumping Essence",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Dehydrated skin Skin needing a plumping hydration step"
  },
  {
    "brand": "Yellow Skincare",
    "product": "OTMS",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Not specified in the catalogue"
  },
  {
    "brand": "Alluskin",
    "product": "Purifying Cleanser",
    "category": "Not specified",
    "ingredients": "Highlighted ingredients include 5% glycolic acid, allantoin and witch hazel. Glycolic acid exfoliates; allantoin and witch hazel are included for soothing and skin-conditioning purposes.",
    "skin_type": "Oily or combination skin Dull or rough-textured skin Acne-prone skin that tolerates exfoliating acids Dry or sensitive skin only if it tolerates glycolic acid; start cautiously"
  },
  {
    "brand": "Alluskin",
    "product": "Prebiotic Glycolic Acid Cleanser",
    "category": "Not specified",
    "ingredients": "Glycolic acid is the highlighted exfoliating ingredient",
    "skin_type": "Oily or combination skin Dull or uneven-textured skin Acne-prone skin that tolerates exfoliating acids Sensitive skin: patch-test first, especially if using other exfoliants"
  },
  {
    "brand": "Alluskin",
    "product": "Hydrating Toner",
    "category": "Not specified",
    "ingredients": "Highlighted ingredients include rose damask water (Rosa damascena flower water) and allantoin, positioned for hydration and soothing.",
    "skin_type": "Dry skin Dehydrated skin Sensitive skin Normal or combination skin needing hydration"
  },
  {
    "brand": "Alluskin",
    "product": "Lightbulb Serum",
    "category": "Not specified",
    "ingredients": "Highlighted ingredients include arbutin, glutathione, vitamin C and rosemary, marketed for brightening, soothing, hydration and the appearance of dark spots. The exact vitamin C form.",
    "skin_type": "Dull skin Skin with the appearance of dark spots or post-acne marks Normal, combination or oily skin Dry skin, if paired with a moisturizer"
  },
  {
    "brand": "Alluskin",
    "product": "Barrier Cream",
    "category": "Not specified",
    "ingredients": "Highlighted ingredients include jojoba oil, niacinamide, ceramide and vitamin E, positioned to moisturize and support the skin barrier. The exact ceramide type.",
    "skin_type": "Dry skin Dehydrated skin Sensitive or barrier-impaired skin Normal or combination skin, depending on how rich it feels"
  },
  {
    "brand": "Alluskin",
    "product": "Barrier Sun Shield SPF40 PA++++",
    "category": "Not specified",
    "ingredients": "Not provided in the catalogue",
    "skin_type": "Normal skin Combination skin Oily skin, if the finish feels comfortable Dry skin, with moisturizer underneath if needed"
  },
  {
    "brand": "Alluskin",
    "product": "Porefining Salicylic Acid Clay Mask",
    "category": "Not specified",
    "ingredients": "Salicylic acid is the highlighted pore-clearing ingredient; the product is described as a wash-off clay mask.",
    "skin_type": "Oily skin Combination skin Congested or blackhead-prone skin Acne-prone skin that tolerates salicylic acid"
  }
]


# ===========================================================================
# DESIGN SYSTEM
# ===========================================================================
ROSE = "#6B4229"        # primary (accessible on ivory, white text passes AA)
ROSE_SOFT = "#C49A72"
BLUSH = "#EFE2D1"
IVORY = "#D7BFA0"
CREAM = "#F3E9DA"
INK = "#3A2A20"
MUTED = "#5C4A3C"
LINE = "#E5D7C5"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&family=Manrope:wght@400;500;600;700&display=swap');

:root {{
  --rose:{ROSE}; --rose-soft:{ROSE_SOFT}; --blush:{BLUSH}; --ivory:{IVORY};
  --cream:{CREAM}; --ink:{INK}; --muted:{MUTED}; --line:{LINE};
  --radius:18px; --shadow:0 1px 2px rgba(58,42,32,.04), 0 8px 24px rgba(58,42,32,.05);
}}
.stApp {{ background:var(--ivory); color:var(--ink); }}
.stApp p, .stApp li, .stApp label, .stApp input, .stApp textarea,
.stApp button, .stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stCaptionContainer"] {{ font-family:'Manrope', system-ui, sans-serif; }}
.stApp h1, .stApp h2, .stApp h3, .stApp h4 {{
  font-family:'Cormorant Garamond', Georgia, serif; color:var(--ink);
  letter-spacing:-.01em; font-weight:600;
}}
.stApp h1 {{ font-size:2.15rem; line-height:1.1; }}
.stApp h2 {{ font-size:1.65rem; }}
.stApp h3 {{ font-size:1.3rem; }}
.block-container {{ padding-top:4.2rem; padding-bottom:3rem; max-width:1240px; }}
footer {{ visibility:hidden; }}

/* Sidebar */
[data-testid="stSidebar"] {{ background:#4A3326; border-right:1px solid #3A2A20; }}
[data-testid="stSidebar"] [role="radiogroup"] label p {{ color:#F3E9DA !important; }}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {{ color:var(--ink) !important; }}
[data-testid="stSidebar"] hr {{ border-color:rgba(243,233,218,.25) !important; }}
[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] svg, [data-testid="stSidebarHeader"] svg {{ color:#F3E9DA !important; fill:#F3E9DA; }}
.stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] p {{ color:var(--muted) !important; opacity:1 !important; }}
[data-testid="stSidebar"] [role="radiogroup"] label {{
  padding:.42rem .65rem; border-radius:12px; margin-bottom:2px; width:100%;
  transition:background .15s ease;
}}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {{ background:rgba(255,255,255,.1); }}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{ background:#fff; box-shadow:var(--shadow); }}
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {{ display:none; }}
[data-testid="stSidebar"] [role="radiogroup"] p {{ font-size:.93rem; font-weight:500; }}

/* Buttons */
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {{
  width:100%; border-radius:999px; font-weight:600; padding:.5rem 1.1rem;
  border:1px solid var(--line); background:#fff; color:var(--ink);
  transition:all .15s ease; min-height:2.6rem;
}}
.stButton > button:hover, .stFormSubmitButton > button:hover {{
  border-color:var(--rose-soft); color:var(--rose); background:#fff;
}}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"],
button[data-testid="stBaseButton-primary"], button[data-testid="stBaseButton-primaryFormSubmit"],
button[data-testid="baseButton-primary"], button[data-testid="baseButton-primaryFormSubmit"] {{
  background:var(--rose); color:#fff; border-color:var(--rose);
}}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover,
button[data-testid="stBaseButton-primary"]:hover, button[data-testid="stBaseButton-primaryFormSubmit"]:hover {{
  background:#563521; color:#fff; border-color:#563521;
}}
.stButton > button:disabled {{ opacity:.55; }}

/* Inputs */
.stTextInput input, .stTextArea textarea, .stDateInput input,
[data-baseweb="select"] > div {{ border-radius:12px !important; }}
[data-testid="stFileUploaderDropzone"] {{ background:#fff; border:1.5px dashed var(--rose-soft); border-radius:var(--radius); }}

/* Bordered containers become cards */
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]) {{
  border-radius:var(--radius);
}}
div[data-testid="stVerticalBlockBorderWrapper"] {{ border-color:var(--line) !important; }}
[data-testid="stForm"] {{ border:1px solid var(--line); border-radius:var(--radius); background:#fff; padding:1.3rem 1.4rem; }}
[data-testid="stExpander"] details {{ border-radius:14px; border-color:var(--line); background:#fff; }}
[data-testid="stAlert"] {{ border-radius:14px; }}
[data-testid="stMetric"] {{ background:#fff; border:1px solid var(--line); border-radius:16px; padding:14px 16px; }}
.stTabs [data-baseweb="tab-list"] {{ gap:.4rem; }}
.stTabs [data-baseweb="tab"] {{ border-radius:999px; padding:.35rem .9rem; }}
[data-testid="stChatMessage"] {{ border-radius:18px; padding:.9rem 1rem; }}

/* ---------- SkinKita components ---------- */
.jl-eyebrow {{ letter-spacing:.18em; text-transform:uppercase; font-size:.7rem; font-weight:700; color:var(--rose); margin-bottom:.35rem; }}
.jl-page-head {{ margin:0 0 1.4rem 0; padding-bottom:1.1rem; border-bottom:1px solid var(--line); }}
.jl-page-head h1 {{ margin:0 0 .35rem 0; padding:0; }}
.jl-page-head p {{ color:var(--muted); margin:0; max-width:760px; font-size:.98rem; }}
.jl-muted {{ color:var(--muted); font-size:.88rem; }}
.jl-section {{ margin:2.4rem 0 1rem 0; display:flex; justify-content:space-between; align-items:flex-end; gap:1rem; }}
.jl-section h2 {{ margin:0; padding:0; }}
.jl-section p {{ margin:.2rem 0 0 0; color:var(--muted); font-size:.92rem; }}

.jl-hero {{ padding:1.2rem 0 0 0; }}
.jl-hero h1 {{ font-size:3.6rem !important; line-height:1.02 !important; margin:.2rem 0 .9rem 0 !important; padding:0 !important; }}
.jl-hero h1 em {{ font-style:italic; color:var(--rose); }}
.jl-hero p.lead {{ font-size:1.06rem; color:#5C4A3C; max-width:540px; line-height:1.65; margin-bottom:1.1rem; }}
.jl-trust {{ display:flex; gap:1.1rem; flex-wrap:wrap; color:var(--muted); font-size:.82rem; margin-top:.6rem; }}
.jl-trust span::before {{ content:"✓"; color:var(--rose); margin-right:.35rem; font-weight:700; }}

.jl-showcase {{ position:relative; background:linear-gradient(160deg,#F4E9DA 0%,#FAF2E8 100%); border-radius:28px; padding:1.6rem; min-height:330px; border:1px solid #EEDFCC; overflow:hidden; }}
.jl-showcase::after {{ content:""; position:absolute; width:260px; height:260px; border-radius:50%; right:-70px; top:-80px; background:radial-gradient(circle,rgba(255,255,255,.9),rgba(255,255,255,0) 70%); }}
.jl-mini {{ position:relative; z-index:1; background:#fff; border-radius:18px; padding:1rem 1.1rem; box-shadow:var(--shadow); margin-bottom:.8rem; border:1px solid #F2E7DA; }}
.jl-mini .k {{ font-size:.7rem; letter-spacing:.14em; text-transform:uppercase; color:var(--muted); font-weight:700; }}
.jl-mini .v {{ font-family:'Cormorant Garamond',serif; font-size:2rem; font-weight:600; color:var(--ink); line-height:1.1; }}
.jl-mini .s {{ font-size:.82rem; color:var(--muted); }}
.jl-mini-row {{ display:grid; grid-template-columns:1fr 1fr; gap:.8rem; }}

.jl-stats {{ display:grid; grid-template-columns:repeat(4,1fr); gap:0; background:#fff; border:1px solid var(--line); border-radius:var(--radius); margin:1.8rem 0 .4rem 0; }}
.jl-stat {{ padding:1.1rem 1.3rem; border-right:1px solid var(--line); }}
.jl-stat:last-child {{ border-right:none; }}
.jl-stat .v {{ font-family:'Cormorant Garamond',serif; font-size:1.9rem; font-weight:600; line-height:1; }}
.jl-stat .k {{ font-size:.8rem; color:var(--muted); margin-top:.3rem; }}

.jl-grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(230px,1fr)); gap:1rem; }}
.jl-tile {{ background:#fff; border:1px solid var(--line); border-radius:var(--radius); padding:1.1rem 1.2rem; margin-bottom:.5rem; }}
.jl-tile h4 {{ margin:.55rem 0 .3rem 0 !important; padding:0 !important; font-size:1.2rem !important; }}
.jl-tile p {{ margin:0; color:var(--muted); font-size:.87rem; line-height:1.55; }}
.jl-tile .count {{ font-size:.75rem; font-weight:700; color:var(--rose); letter-spacing:.06em; text-transform:uppercase; }}
.jl-icon {{ width:38px; height:38px; border-radius:12px; background:var(--blush); display:flex; align-items:center; justify-content:center; color:var(--rose); }}
.jl-icon svg {{ width:20px; height:20px; }}

.jl-feature {{ background:#fff; border:1px solid var(--line); border-radius:var(--radius); padding:1.15rem 1.2rem .9rem 1.2rem; min-height:150px; margin-bottom:.5rem; }}
.jl-feature h4 {{ margin:.6rem 0 .25rem 0 !important; padding:0 !important; font-size:1.18rem !important; }}
.jl-feature p {{ margin:0; color:var(--muted); font-size:.86rem; line-height:1.5; }}

.jl-band {{ background:#fff; border:1px solid var(--line); border-radius:24px; padding:1.8rem 2rem; }}
.jl-band h2 {{ margin:.1rem 0 .5rem 0 !important; padding:0 !important; }}
.jl-steps {{ display:grid; grid-template-columns:repeat(3,1fr); gap:1rem; margin-top:1.1rem; }}
.jl-step .n {{ width:28px; height:28px; border-radius:50%; background:var(--blush); color:var(--rose); font-weight:700; font-size:.8rem; display:flex; align-items:center; justify-content:center; margin-bottom:.45rem; }}
.jl-step b {{ font-size:.92rem; }}
.jl-step p {{ margin:.2rem 0 0 0; color:var(--muted); font-size:.84rem; }}

.jl-chip {{ display:inline-block; background:var(--blush); color:#7A4A2C; padding:3px 10px; border-radius:999px; font-size:.74rem; font-weight:600; margin:2px 4px 2px 0; }}
.jl-chip.neutral {{ background:var(--cream); color:#685849; }}
.jl-chip.outline {{ background:transparent; border:1px solid var(--line); color:var(--muted); }}
.jl-chip.ok {{ background:#EAF1EA; color:#3F6047; }}
.jl-chip.warn {{ background:#F8EEDD; color:#7A5A22; }}

.jl-pcard-head {{ display:flex; gap:.8rem; align-items:flex-start; }}
.jl-mono {{ flex:0 0 52px; height:52px; border-radius:14px; display:flex; align-items:center; justify-content:center; font-family:'Cormorant Garamond',serif; font-weight:700; font-size:1.25rem; color:#6B4229; }}
.jl-pimg {{ position:relative; border-radius:14px; overflow:hidden; background:linear-gradient(160deg,#FCF9F4,#F2E7DA);
  border:1px solid var(--line); height:180px; display:flex; align-items:center; justify-content:center; }}
.jl-pimg.big {{ height:300px; }}
.jl-pimg.small {{ height:130px; }}
.jl-pimg-art {{ width:96px; height:96px; color:var(--rose-soft); opacity:.85; }}
.jl-pimg.small .jl-pimg-art {{ width:70px; height:70px; }}
.jl-pimg-art svg {{ width:100%; height:100%; }}
.jl-pimg-photo {{ position:absolute; inset:0; background-color:#fff; background-size:contain; background-position:center;
  background-repeat:no-repeat; }}
.jl-pimg-tag {{ position:absolute; left:.6rem; bottom:.55rem; font-size:.64rem; font-weight:700; letter-spacing:.1em;
  text-transform:uppercase; color:var(--muted); background:rgba(255,255,255,.85); border-radius:999px; padding:.2rem .55rem; }}
.jl-pcard-brand {{ font-size:.7rem; letter-spacing:.14em; text-transform:uppercase; font-weight:700; color:var(--rose); }}
.jl-pcard-name {{ font-family:'Cormorant Garamond',serif; font-size:1.22rem; font-weight:600; line-height:1.2; color:var(--ink); margin:.1rem 0 .35rem 0; min-height:2.9rem; }}
.jl-pcard-text {{ color:var(--muted); font-size:.83rem; line-height:1.5; margin:.55rem 0 .2rem 0; min-height:3.8rem; }}

.jl-notice {{ background:#fff; border:1px solid var(--line); border-left:3px solid var(--rose-soft); border-radius:14px; padding:.85rem 1rem; color:#5C4A3C; font-size:.88rem; margin:.4rem 0 1rem 0; }}
.jl-notice b {{ color:var(--ink); }}
.jl-empty {{ text-align:center; padding:2.4rem 1rem; background:#fff; border:1px dashed var(--line); border-radius:var(--radius); color:var(--muted); }}
.jl-empty h4 {{ margin:.6rem 0 .3rem 0 !important; padding:0 !important; color:var(--ink); }}
.jl-empty .jl-icon {{ margin:0 auto; }}

.jl-kv {{ display:grid; grid-template-columns:repeat(4,1fr); gap:.7rem; margin:.4rem 0 .8rem 0; }}
.jl-kv div {{ background:#fff; border:1px solid var(--line); border-radius:14px; padding:.8rem .95rem; }}
.jl-kv .k {{ font-size:.7rem; letter-spacing:.12em; text-transform:uppercase; color:var(--muted); font-weight:700; }}
.jl-kv .v {{ font-family:'Cormorant Garamond',serif; font-size:1.35rem; font-weight:600; }}

.jl-step-label {{ display:flex; align-items:center; gap:.6rem; margin:.9rem 0 .4rem 0; }}
.jl-step-label .n {{ width:26px; height:26px; border-radius:50%; background:var(--rose); color:#fff; font-weight:700; font-size:.78rem; display:flex; align-items:center; justify-content:center; }}
.jl-step-label b {{ font-size:.95rem; }}
.jl-step-label span.opt {{ font-size:.75rem; color:var(--muted); }}

.jl-table {{ width:100%; border-collapse:separate; border-spacing:0; background:#fff; border:1px solid var(--line); border-radius:var(--radius); overflow:hidden; font-size:.86rem; }}
.jl-table th, .jl-table td {{ padding:.75rem .9rem; text-align:left; vertical-align:top; border-bottom:1px solid var(--line); }}
.jl-table tr:last-child td {{ border-bottom:none; }}
.jl-table th {{ background:#FAF3EA; font-weight:700; color:var(--ink); }}
.jl-table td.lab {{ color:var(--muted); font-weight:600; width:170px; background:#FCF9F4; }}
.jl-scroll {{ overflow-x:auto; }}

.jl-footer {{ margin-top:3.5rem; padding:1.6rem 0 .5rem 0; border-top:1px solid var(--line); display:flex; justify-content:space-between; gap:1.5rem; flex-wrap:wrap; color:var(--muted); font-size:.82rem; }}
.jl-footer .brand {{ font-family:'Cormorant Garamond',serif; font-size:1.35rem; color:var(--ink); font-weight:700; letter-spacing:.08em; }}
.jl-footer p {{ margin:.2rem 0; max-width:520px; }}

.jl-side-brand {{ font-family:'Cormorant Garamond',serif; font-size:1.9rem; font-weight:700; letter-spacing:.14em; color:#F3E9DA; line-height:1; }}
.jl-side-tag {{ font-size:.78rem; color:#E3CFB4; margin:.25rem 0 .2rem 0; }}
[data-testid="stSidebar"] .jl-muted {{ color:#E3CFB4; }}
.jl-side-card {{ background:#fff; border:1px solid var(--line); border-radius:14px; padding:.75rem .85rem; font-size:.82rem; color:var(--muted); }}
.jl-side-card b {{ color:var(--ink); }}

@media (max-width: 900px) {{
  .jl-stats {{ grid-template-columns:repeat(2,1fr); }}
  .jl-stat:nth-child(2) {{ border-right:none; }}
  .jl-stat:nth-child(-n+2) {{ border-bottom:1px solid var(--line); }}
  .jl-kv {{ grid-template-columns:repeat(2,1fr); }}
  .jl-steps {{ grid-template-columns:1fr; }}
}}
@media (max-width: 640px) {{
  .block-container {{ padding-top:1.2rem; padding-left:1rem; padding-right:1rem; }}
  .jl-hero h1 {{ font-size:2.5rem !important; }}
  .stApp h1 {{ font-size:1.8rem; }}
  .jl-band {{ padding:1.3rem 1.2rem; }}
  .jl-showcase {{ min-height:0; }}
  .jl-pcard-name, .jl-pcard-text {{ min-height:0; }}
  .jl-section {{ flex-direction:column; align-items:flex-start; }}
}}

/* ---------- Homepage (image-led, beige & brown) ---------- */
.sk-announce {{ display:flex; justify-content:center; flex-wrap:wrap; gap:.6rem; background:var(--ink); color:#F3E9DA;
  font-size:.76rem; font-weight:600; letter-spacing:.06em; text-transform:uppercase; padding:.6rem 1rem; border-radius:12px; margin:0 0 1.4rem 0; }}
.sk-announce .dot {{ color:var(--rose-soft); }}
.sk-tag {{ display:inline-block; font-size:.68rem; font-weight:700; letter-spacing:.14em; text-transform:uppercase;
  color:var(--rose); background:var(--blush); border:1px solid var(--line); padding:.32rem .7rem; border-radius:999px; margin-bottom:.7rem; }}
.sk-tag.light {{ color:#fff; background:rgba(255,255,255,.18); border-color:rgba(255,255,255,.35); }}
.sk-hero-box {{ background:#fff; border:1px solid var(--line); border-radius:26px; padding:2rem 2rem 1.6rem 2rem;
  box-shadow:0 18px 40px rgba(58,42,32,.07); margin-bottom:.9rem; }}
.sk-hero-box h1 {{ font-size:3.3rem !important; line-height:1.02 !important; margin:.1rem 0 .8rem 0 !important; padding:0 !important; }}
.sk-hero-box h1 em {{ color:var(--rose); font-style:italic; }}
.sk-hero-box p {{ color:#5C4A3C; line-height:1.65; font-size:1.02rem; margin-bottom:1.1rem; }}
.sk-hero-stats {{ display:grid; grid-template-columns:repeat(3,1fr); gap:.6rem; }}
.sk-hero-stats div {{ background:var(--cream); border:1px solid var(--line); border-radius:14px; padding:.7rem .8rem; text-align:center; }}
.sk-hero-stats b {{ display:block; font-family:'Cormorant Garamond',serif; font-size:1.8rem; line-height:1; color:var(--ink); }}
.sk-hero-stats span {{ font-size:.72rem; color:var(--muted); font-weight:600; text-transform:uppercase; letter-spacing:.06em; }}
.sk-collage {{ position:relative; height:520px; }}
.sk-col-a, .sk-col-b {{ position:absolute; border-radius:26px; background-size:cover; background-position:center 25%;
  box-shadow:0 18px 44px rgba(58,42,32,.18); border:6px solid #fff; }}
.sk-col-a {{ left:0; top:0; width:60%; height:82%; }}
.sk-col-b {{ right:0; bottom:0; width:52%; height:64%; }}
.sk-float {{ position:absolute; left:4%; bottom:2%; background:rgba(255,255,255,.95); border:1px solid var(--line); border-radius:16px;
  padding:.75rem 1rem; box-shadow:0 10px 28px rgba(58,42,32,.14); max-width:210px; }}
.sk-float .k {{ font-size:.64rem; font-weight:700; letter-spacing:.12em; text-transform:uppercase; color:var(--muted); }}
.sk-float .v {{ font-family:'Cormorant Garamond',serif; font-size:1.4rem; font-weight:700; color:var(--ink); line-height:1.1; }}
.sk-float .s {{ font-size:.76rem; color:var(--muted); }}
.sk-badges {{ display:grid; grid-template-columns:repeat(4,1fr); gap:.8rem; margin:2rem 0 .4rem 0; }}
.sk-badges > div {{ background:#fff; border:1px solid var(--line); border-radius:18px; padding:1rem 1.1rem; }}
.sk-badges .ic {{ display:inline-flex; width:34px; height:34px; border-radius:50%; background:var(--blush); color:var(--rose);
  align-items:center; justify-content:center; font-weight:700; margin-bottom:.5rem; }}
.sk-badges b {{ display:block; font-size:.92rem; }}
.sk-badges p {{ margin:.2rem 0 0 0; font-size:.8rem; color:var(--muted); line-height:1.5; }}
.sk-marquee {{ overflow:hidden; background:var(--cream); border:1px solid var(--line); border-radius:16px; margin:1.4rem 0 .4rem 0; padding:.85rem 0;
  -webkit-mask-image:linear-gradient(90deg,transparent,#000 6%,#000 94%,transparent); mask-image:linear-gradient(90deg,transparent,#000 6%,#000 94%,transparent); }}
.sk-track {{ display:flex; align-items:center; gap:1.6rem; width:max-content; animation:sk-scroll 50s linear infinite; }}
.sk-track span {{ font-family:'Cormorant Garamond',serif; font-size:1.4rem; font-weight:600; color:var(--ink); white-space:nowrap; letter-spacing:.04em; }}
.sk-track i {{ font-style:normal; color:var(--rose-soft); font-size:.8rem; }}
@keyframes sk-scroll {{ from {{ transform:translateX(0); }} to {{ transform:translateX(-50%); }} }}
.sk-cat {{ position:relative; height:230px; border-radius:20px; background-size:cover; background-position:center; overflow:hidden;
  margin-bottom:.45rem; border:1px solid var(--line); transition:transform .25s ease, box-shadow .25s ease; }}
.sk-cat:hover {{ transform:translateY(-3px); box-shadow:0 14px 30px rgba(58,42,32,.2); }}
.sk-cat-txt {{ position:absolute; left:.8rem; right:.8rem; bottom:.8rem; background:rgba(250,246,239,.94); border-radius:14px; padding:.6rem .8rem; }}
.sk-cat-txt h4 {{ margin:0 !important; padding:0 !important; font-size:1.25rem !important; color:var(--ink) !important; }}
.sk-cat-txt span {{ font-size:.7rem; font-weight:700; letter-spacing:.1em; text-transform:uppercase; color:var(--rose); }}
.sk-person {{ height:380px; border-radius:24px; background-size:cover; background-position:center 25%; display:flex; align-items:flex-end;
  padding:1rem; margin-bottom:.5rem; }}
.sk-glass {{ background:rgba(45,30,20,.55); backdrop-filter:blur(8px); -webkit-backdrop-filter:blur(8px); border:1px solid rgba(255,255,255,.22);
  border-radius:18px; padding:1.1rem 1.3rem; color:#fff; max-width:420px; }}
.sk-glass h3, .sk-glass h2 {{ color:#fff !important; margin:.1rem 0 .35rem 0 !important; padding:0 !important; }}
.sk-glass h3 {{ font-size:1.7rem !important; }}
.sk-glass p {{ color:#F3E9DA; margin:0; font-size:.9rem; line-height:1.55; }}
.sk-glass.wide {{ background:rgba(250,246,239,.93); color:var(--ink); border-color:var(--line); max-width:600px; padding:1.6rem 1.8rem; }}
.sk-glass.wide h2 {{ color:var(--ink) !important; font-size:2.1rem !important; }}
.sk-glass.wide p {{ color:#5C4A3C; }}
.sk-glass.dark {{ max-width:500px; padding:1.6rem 1.8rem; }}
.sk-glass.dark h2 {{ font-size:2.3rem !important; }}
.sk-step {{ background:#fff; border:1px solid var(--line); border-radius:20px; padding:1.2rem 1.2rem 1rem 1.2rem; margin-bottom:.45rem; min-height:190px; }}
.sk-step .num {{ font-family:'Cormorant Garamond',serif; font-size:2.4rem; font-weight:700; color:var(--rose-soft); line-height:1; }}
.sk-step h4 {{ margin:.4rem 0 .25rem 0 !important; padding:0 !important; font-size:1.3rem !important; }}
.sk-step p {{ margin:0 0 .6rem 0; font-size:.86rem; color:var(--muted); }}
.sk-step .cnt {{ display:inline-block; font-size:.7rem; font-weight:700; letter-spacing:.08em; text-transform:uppercase; color:var(--rose);
  background:var(--blush); border-radius:999px; padding:.25rem .6rem; }}
.sk-edit-img {{ height:470px; border-radius:26px; background-size:cover; background-position:center; border:6px solid #fff;
  box-shadow:0 18px 44px rgba(58,42,32,.14); }}
.sk-box {{ background:#fff; border:1px solid var(--line); border-radius:24px; padding:1.8rem 2rem; margin:.4rem 0 .8rem 0; }}
.sk-box h2 {{ font-size:2.2rem !important; line-height:1.1 !important; margin:.1rem 0 .7rem 0 !important; padding:0 !important; }}
.sk-box p {{ color:#5C4A3C; line-height:1.65; }}
.sk-box p.fine {{ font-size:.8rem; color:var(--muted); margin:0; }}
.sk-checks {{ display:grid; gap:.5rem; margin:1rem 0; }}
.sk-checks div {{ display:flex; align-items:center; gap:.7rem; font-size:.9rem; background:var(--cream); border-radius:12px; padding:.55rem .7rem; }}
.sk-checks b {{ width:26px; height:26px; flex:0 0 26px; border-radius:50%; background:var(--rose); color:#fff;
  display:flex; align-items:center; justify-content:center; font-size:.78rem; }}
.sk-band {{ border-radius:26px; background-size:cover; background-position:center; padding:3rem 2.4rem; margin-bottom:.8rem; }}
.sk-pills {{ display:flex; flex-wrap:wrap; gap:.45rem; margin-top:1rem; }}
.sk-pill {{ background:#fff; border:1px solid var(--line); border-radius:999px; padding:.4rem .8rem; font-size:.82rem; font-weight:600; color:var(--ink); }}
.sk-pill em {{ font-style:normal; color:var(--rose); margin-left:.25rem; }}
.sk-tip {{ background:var(--cream); border:1px solid var(--line); border-radius:20px; padding:1.1rem 1.2rem; min-height:200px; }}
.sk-tip .q {{ font-family:'Cormorant Garamond',serif; font-size:3rem; line-height:.6; color:var(--rose-soft); height:1.2rem; }}
.sk-tip h4 {{ margin:.3rem 0 .3rem 0 !important; padding:0 !important; font-size:1.2rem !important; }}
.sk-tip p {{ margin:0; font-size:.84rem; color:#5C4A3C; line-height:1.55; }}
.sk-sun {{ border-radius:26px; background-size:cover; background-position:center; padding:3.2rem 2.4rem; margin-bottom:.8rem; }}
.sk-credit {{ font-size:.72rem; color:var(--muted); margin-top:1.4rem; }}
[class*="st-key-cat_"] button, [class*="st-key-concern_"] button, [class*="st-key-brand_"] button,
[class*="st-key-hero_cta"] button, [class*="st-key-home_"] button {{ width:100%; }}
[class*="st-key-concern_"] button {{ justify-content:space-between; }}
@media (max-width: 1000px) {{
  .sk-badges {{ grid-template-columns:repeat(2,1fr); }}
  .sk-collage {{ height:420px; }}
}}
@media (max-width: 640px) {{
  .sk-hero-box {{ padding:1.4rem 1.2rem; }}
  .sk-hero-box h1 {{ font-size:2.4rem !important; }}
  .sk-collage {{ height:340px; }}
  .sk-badges {{ grid-template-columns:1fr; }}
  .sk-band, .sk-sun {{ padding:1.4rem 1rem; }}
  .sk-box h2, .sk-glass.wide h2, .sk-glass.dark h2 {{ font-size:1.8rem !important; }}
}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# Simple line icons (inline SVG, no external dependency)
_SVG = {
    "leaf": '<path d="M5 19c8 0 14-6 14-14C11 5 5 11 5 19Z"/><path d="M5 19 13 11"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/>',
    "flask": '<path d="M9 3h6M10 3v6L5 18a2 2 0 0 0 1.8 3h10.4A2 2 0 0 0 19 18l-5-9V3"/><path d="M7.5 14h9"/>',
    "face": '<circle cx="12" cy="12" r="8.5"/><path d="M9 10h.01M15 10h.01"/><path d="M9 15c1.7 1.3 4.3 1.3 6 0"/>',
    "sparkle": '<path d="M12 3v5M12 16v5M3 12h5M16 12h5"/><path d="m6.5 6.5 2.5 2.5M15 15l2.5 2.5M6.5 17.5 9 15M15 9l2.5-2.5"/>',
    "routine": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7v5l3 2"/>',
    "scale": '<path d="M12 4v16M7 20h10"/><path d="M5 8h14"/><path d="m5 8-3 6a3 3 0 0 0 6 0L5 8ZM19 8l-3 6a3 3 0 0 0 6 0l-3-6Z"/>',
    "chart": '<path d="M4 20V4M4 20h16"/><path d="m8 15 3-4 3 2 5-6"/>',
    "chat": '<path d="M5 18.5V6a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H8l-3 2.5Z"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/>',
    "drop": '<path d="M12 3.5s6 6.3 6 10.5a6 6 0 0 1-12 0c0-4.2 6-10.5 6-10.5Z"/>',
    "box": '<path d="M4 8 12 4l8 4v8l-8 4-8-4V8Z"/><path d="M4 8l8 4 8-4M12 12v8"/>',
}


def icon(name):
    return ('<div class="jl-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
            f'{_SVG.get(name, _SVG["leaf"])}</svg></div>')


def esc(x):
    return html.escape(str(x if x is not None else ""))


def render_html(markup):
    """Render HTML safely through st.markdown (strip indentation so Markdown
    never turns it into a code block)."""
    st.markdown("\n".join(line.strip() for line in markup.splitlines() if line.strip()),
                unsafe_allow_html=True)


def page_header(eyebrow, title, description):
    render_html(f"""
    <div class="jl-page-head">
      <div class="jl-eyebrow">{esc(eyebrow)}</div>
      <h1>{esc(title)}</h1>
      <p>{esc(description)}</p>
    </div>""")


def section_header(title, description=""):
    desc = f"<p>{esc(description)}</p>" if description else ""
    render_html(f'<div class="jl-section"><div><h2>{esc(title)}</h2>{desc}</div></div>')


def notice(text_html):
    render_html(f'<div class="jl-notice">{text_html}</div>')


def empty_state(title, text, icon_name="search"):
    render_html(f'<div class="jl-empty">{icon(icon_name)}<h4>{esc(title)}</h4><div>{esc(text)}</div></div>')


def chips(items, cls=""):
    return "".join(f'<span class="jl-chip {cls}">{esc(i)}</span>' for i in items)


def footer():
    render_html(f"""
    <div class="jl-footer">
      <div>
        <div class="brand">SkinKita</div>
        <p>Smart Skincare, Proudly Local — a discovery platform for Malaysian local skincare.</p>
      </div>
      <div>
        <p><b>Educational prototype.</b> SkinKita does not diagnose skin conditions or replace a dermatologist.</p>
        <p>Product details reflect the SkinKita catalogue ({len(PRODUCTS)} entries). Always verify ingredients and usage on the official packaging and patch test new products.</p>
      </div>
    </div>""")


# ===========================================================================
# CATALOGUE HELPERS (original logic preserved; improvements noted inline)
# ===========================================================================
def normalize(s):
    return re.sub(r"\s+", " ", str(s or "")).strip().lower()


def product_frame():
    return pd.DataFrame(PRODUCTS)


KNOWN_INGREDIENTS = {
    "niacinamide": "Supports skin barrier and helps improve uneven tone; results depend on concentration and formulation.",
    "hyaluronic acid": "Humectant that attracts water to help hydrate the skin.",
    "sodium hyaluronate": "Humectant form of hyaluronic acid used for hydration.",
    "glycerin": "Humectant that attracts water and supports skin hydration.",
    "panthenol": "Pro-vitamin B5; skin-conditioning, soothing and hydration support.",
    "centella asiatica": "Skin-conditioning botanical commonly used in soothing-focused formulas.",
    "cica": "Common name associated with Centella asiatica; check the exact INCI name.",
    "allantoin": "Skin-conditioning ingredient often used in soothing formulas.",
    "ceramide": "Skin-identical lipid that supports the skin barrier.",
    "salicylic acid": "Oil-soluble exfoliating acid commonly used for clogged pores; may irritate some users.",
    "glycolic acid": "Alpha hydroxy acid (AHA) used for exfoliation; can increase irritation and sun sensitivity.",
    "mandelic acid": "AHA used for exfoliation; introduce gradually.",
    "lactic acid": "AHA used for exfoliation and skin conditioning.",
    "pha": "Polyhydroxy acid family; exfoliating, often positioned as a gentler acid option.",
    "retinol": "Vitamin A derivative used for acne and visible signs of ageing; can irritate and is not suitable during pregnancy without clinician advice.",
    "azelaic": "Ingredient family used in products targeting blemishes and uneven tone; exact derivative matters.",
    "tranexamic acid": "Used in products targeting the appearance of uneven tone and dark spots.",
    "alpha-arbutin": "Skin-brightening ingredient used to target the appearance of dark spots.",
    "arbutin": "Skin-brightening ingredient used to target the appearance of uneven tone.",
    "vitamin c": "Antioxidant ingredient family used in brightening products; derivatives vary.",
    "ascorb": "Vitamin C family; antioxidant and brightening support.",
    "squalane": "Emollient that helps soften skin and reduce moisture loss.",
    "beta glucan": "Humectant and skin-conditioning ingredient used in soothing and hydration formulas.",
    "oat": "Oat-derived ingredients can provide skin-conditioning and soothing support.",
    "sulfur": "Used in targeted blemish products; may be drying.",
    "zinc oxide": "Mineral UV filter used in sunscreens.",
    "titanium dioxide": "Mineral UV filter used in sunscreens.",
    "avobenzone": "UV filter that helps protect against UVA when properly formulated.",
    "octinoxate": "UVB filter used in sunscreen formulations.",
}


def _ingredient_pattern(key):
    # Short keys need whole-word matching ("oat" must not match "coat", "pha" not "phase").
    if len(key) <= 4:
        return re.compile(r"\b" + re.escape(key) + r"\b")
    return re.compile(r"\b" + re.escape(key))


_INGREDIENT_PATTERNS = {k: _ingredient_pattern(k) for k in KNOWN_INGREDIENTS}


def recognised_ingredients(text):
    """Return (key, description) pairs for known ingredients mentioned in text."""
    t = normalize(text).replace("-", " ").replace("alpha arbutin", "alpha-arbutin")
    found, seen = [], set()
    for key, desc in KNOWN_INGREDIENTS.items():
        if _INGREDIENT_PATTERNS[key].search(t) and desc not in seen:
            found.append((key, desc))
            seen.add(desc)
    return found


def infer_ingredient_function(text):
    return [desc for _, desc in recognised_ingredients(text)]


CONCERNS = [
    "Acne & clogged pores", "Dark spots & post-acne marks", "Dryness & dehydration",
    "Sensitivity & redness", "Dullness & rough texture", "Fine lines & ageing",
]


def concern_matches(product, concerns):
    blob = normalize(product["product"] + " " + product["ingredients"] + " " + product["skin_type"])
    tags = {
        "Acne & clogged pores": ["acne", "blemish", "salicylic", "sulfur", "pore", "sebum", "breakout"],
        "Dark spots & post-acne marks": ["dark spot", "uneven tone", "brightening", "niacinamide", "arbutin", "tranexamic", "post-breakout"],
        "Dryness & dehydration": ["dry", "dehydrat", "hydrating", "hyaluronic", "glycerin", "moistur", "ceramide"],
        "Sensitivity & redness": ["sensitive", "soothing", "cica", "centella", "oat", "panthenol", "allantoin", "calming"],
        "Dullness & rough texture": ["dull", "rough", "texture", "aha", "bha", "glycolic", "mandelic", "exfoliat"],
        "Fine lines & ageing": ["retinol", "peptide", "collagen", "bakuchiol", "fine line", "ageing", "aging"],
    }
    return [c for c in concerns if any(term in blob for term in tags.get(c, []))]


def score_product(p, skin_type, concerns, sensitivity, budget):
    score = 0
    stxt = normalize(p["skin_type"])
    if skin_type.lower() in stxt:
        score += 4
    elif skin_type == "Combination" and ("normal" in stxt or "oily" in stxt):
        score += 1
    elif skin_type == "Not sure":
        score += 1
    matched = concern_matches(p, concerns)
    score += 2 * len(matched)
    blob = normalize(p["product"] + " " + p["ingredients"] + " " + p["skin_type"])
    if sensitivity == "Very sensitive":
        if any(x in blob for x in ["sensitive", "soothing", "centella", "cica", "oat", "panthenol", "allantoin"]):
            score += 2
        if any(x in blob for x in ["glycolic", "aha", "bha", "retinol", "peeling", "exfoliat", "scrub"]):
            score -= 4
    elif sensitivity == "Somewhat sensitive":
        if any(x in blob for x in ["glycolic", "aha", "bha", "retinol", "peeling", "exfoliat", "scrub"]):
            score -= 2
    return score, matched


# ---- Product type grouping -------------------------------------------------
# The raw "category" field mixes product types with product-line names
# (e.g. "SAFI Acne Solutions", "Not specified"). For browsing and routines we
# derive a grouped type from the product NAME first, then the category. The
# original category is always still shown.
_TYPE_RULES = [
    ("Range / set", lambda n: n.count("brighten up") > 1 or n.endswith("series")),
    ("Sunscreen", lambda n: bool(re.search(r"\bspf\s?\d|sunscreen|sun shield|sunstick|sun stick|uv milk|sun cushion|sundation|uv shield|sun lotion|sun protection", n))),
    ("Cleanser", lambda n: bool(re.search(r"cleans|micellar|makeup remov|make-up remov|face wash", n))),
    ("Eye care", lambda n: bool(re.search(r"\beye (mask|serum|cream|gel)", n))),
    ("Mask", lambda n: bool(re.search(r"\bmask\b", n))),
    ("Exfoliant", lambda n: bool(re.search(r"exfoliant|exfoliat|peeling|scrub", n))),
    ("Spot treatment", lambda n: bool(re.search(r"\bspot\b", n)) and not re.search(r"serum|ampoule|dark spot", n)),
    ("Moisturiser", lambda n: bool(re.search(r"moistur|cream|pudding|lotion|emulsion|\bbalm\b", n))),
    ("Toner / essence", lambda n: bool(re.search(r"toner|toning|essence|\bmist\b|\bpads?\b", n))),
    ("Facial oil", lambda n: bool(re.search(r"\boil\b", n)) and "serum" not in n),
    ("Serum / treatment", lambda n: bool(re.search(r"serum|ampoule|booster|\bdrops?\b|elixir|fluid|treatment|concentrate", n))),
]
_CATEGORY_RULES = [
    ("Cleanser", "cleans"), ("Exfoliant", "exfoli"), ("Mask", "mask"), ("Eye care", "eye"),
    ("Toner / essence", "toner"), ("Toner / essence", "mist"), ("Serum / treatment", "serum"),
    ("Moisturiser", "moistur"), ("Cleanser", "makeup remov"), ("Sunscreen", "sunscreen"),
]
PRODUCT_TYPES = ["Cleanser", "Toner / essence", "Serum / treatment", "Moisturiser", "Sunscreen",
                 "Exfoliant", "Mask", "Spot treatment", "Eye care", "Facial oil", "Range / set", "Other"]


def get_product_type(product):
    name = normalize(product.get("product", ""))
    category = normalize(product.get("category", ""))
    for ptype, rule in _TYPE_RULES:
        if rule(name):
            return ptype
    for ptype, key in _CATEGORY_RULES:
        # "Exfoliant & sunscreen" is a mixed category: never treat an
        # exfoliant as a sunscreen because of it.
        if key in category and not (key == "sunscreen" and "exfoli" in category):
            return ptype
    return "Other"


def get_product_role(product):
    """Map a product to a routine step. Uses the grouped product type so that
    products filed under line names (e.g. 'SAFI Acne Solutions') are included,
    and exfoliants are never offered as sunscreen."""
    ptype = get_product_type(product)
    return ptype if ptype in ("Cleanser", "Toner / essence", "Serum / treatment", "Moisturiser", "Sunscreen") else "Other"


def ingredient_status(product):
    raw = str(product.get("ingredients", "") or "")
    low = raw.lower()
    if not raw.strip() or "not provided" in low:
        return "none"
    if low.startswith("highlighted") or "highlighted ingredient" in low or raw.count(",") < 5:
        return "key"
    return "full"


INGREDIENT_STATUS_LABEL = {"full": "Full ingredient list", "key": "Key ingredients only", "none": "Ingredients not provided"}

ENTRIES = []
for _i, _p in enumerate(PRODUCTS):
    ENTRIES.append(dict(_p, id=_i, ptype=get_product_type(_p), ingr=ingredient_status(_p)))
BRANDS = sorted({p["brand"] for p in PRODUCTS})
BRAND_COUNTS = {b: sum(1 for p in PRODUCTS if p["brand"] == b) for b in BRANDS}
TYPE_COUNTS = {t: sum(1 for e in ENTRIES if e["ptype"] == t) for t in PRODUCT_TYPES}
WITH_INGREDIENTS = sum(1 for e in ENTRIES if e["ingr"] != "none")

_MONO_TONES = ["#EFE2D1", "#EADBC6", "#F0E4D3", "#E9DCCB", "#F2E6D6", "#E8D8C2"]


def brand_tone(brand):
    return _MONO_TONES[BRANDS.index(brand) % len(_MONO_TONES)] if brand in BRANDS else _MONO_TONES[0]


def monogram(brand):
    words = re.findall(r"[A-Za-z]+", brand)
    if not words:
        return "J"
    return (words[0][0] + (words[1][0] if len(words) > 1 else "")).upper()


# ---- Ingredient explorer synonyms (search helpers only, no new data) -------
INGREDIENT_LIBRARY = {
    "Niacinamide": ["niacinamide"],
    "Hyaluronic Acid": ["hyaluronic", "hyaluronate", "hyaluron"],
    "Glycerin": ["glycerin"],
    "Panthenol": ["panthenol"],
    "Centella Asiatica": ["centella", "cica"],
    "Ceramide": ["ceramide"],
    "Salicylic Acid": ["salicylic"],
    "Glycolic Acid": ["glycolic"],
    "Mandelic Acid": ["mandelic"],
    "Retinol": ["retinol"],
    "Alpha-Arbutin": ["alpha-arbutin", "alpha arbutin"],
    "Tranexamic Acid": ["tranexamic"],
    "Vitamin C": ["vitamin c", "ascorb"],
    "Squalane": ["squalane"],
    "Allantoin": ["allantoin"],
    "Sulfur": ["sulfur", "sulphur"],
    "Zinc Oxide": ["zinc oxide"],
}


def mentions_ingredient(product, terms):
    text = normalize(product.get("ingredients", ""))
    if "not provided" in text:
        return False
    return any(t in text for t in terms)


def ingredient_counts():
    return {name: sum(1 for p in PRODUCTS if mentions_ingredient(p, terms))
            for name, terms in INGREDIENT_LIBRARY.items()}


# ===========================================================================
# OPENAI INTEGRATION (preserved: secrets → env, Responses API, store=False)
# ===========================================================================
def get_openai_api_key():
    """Read the API key from Streamlit secrets first, then environment."""
    try:
        key = st.secrets.get("OPENAI_API_KEY", "")
    except Exception:
        key = ""
    return key or os.getenv("OPENAI_API_KEY", "")


def openai_package_available():
    try:
        import openai  # noqa: F401
        return True
    except Exception:
        return False


def ai_available():
    return bool(get_openai_api_key()) and openai_package_available()


def friendly_ai_error(exc):
    """Translate SDK errors into plain language (no secrets are printed)."""
    name = type(exc).__name__
    text = str(exc).lower()
    if name == "AuthenticationError" or "incorrect api key" in text or "invalid_api_key" in text:
        return "The OpenAI API key appears to be invalid or revoked. Update OPENAI_API_KEY in the app's Streamlit secrets."
    if name == "PermissionDeniedError":
        return "The OpenAI account does not have permission for this request or model."
    if name == "RateLimitError" or "quota" in text:
        return "The AI service is busy or the API quota has been reached. Please try again later, or check the billing limits of the OpenAI account."
    if name in ("APIConnectionError", "APITimeoutError"):
        return "SkinKita could not reach the AI service. Check the internet connection and try again."
    if name in ("NotFoundError", "BadRequestError") and "model" in text:
        return "The configured AI model is not available to this API key. Set SKINKITA_CHAT_MODEL / SKINKITA_VISION_MODEL to a model your account can use."
    if isinstance(exc, ModuleNotFoundError):
        return "The OpenAI Python package is not installed. Make sure requirements.txt includes 'openai'."
    return "The AI request could not be completed. Please try again in a moment."


def analyze_skin_photo(uploaded_file):
    """Send an explicitly consented, resized image to a vision model."""
    from PIL import Image
    from openai import OpenAI

    uploaded_file.seek(0)
    image = Image.open(uploaded_file).convert("RGB")
    image.thumbnail((1280, 1280))
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=86, optimize=True)
    encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")
    data_url = f"data:image/jpeg;base64,{encoded}"

    client = OpenAI(api_key=get_openai_api_key())
    model = os.getenv("SKINKITA_VISION_MODEL", os.getenv("JELITA_VISION_MODEL", os.getenv("SKINMATCH_VISION_MODEL", "gpt-5.5")))
    prompt = """You are the visual-observation component of SkinKita, a cosmetic skincare education tool.
Review this face photo ONLY for visible, non-diagnostic cosmetic observations. Do not diagnose acne, rosacea, eczema, infection, or any disease. Do not infer identity, ethnicity, age, health status, or other sensitive traits. Do not claim to measure oil production, hydration, skin barrier function, pore size, or severity with clinical accuracy.

Return a concise report with these headings:
1. Photo quality (lighting, focus, makeup/filters if apparent, and whether the image is suitable)
2. Visible observations (only what is reasonably visible: blemish-like spots, visible redness, uneven-looking tone, dry/flaky-looking areas, shine, or texture; say "not clear" when uncertain)
3. Confidence and limitations (explicitly state that a single photo cannot determine skin type or diagnose a condition)
4. Gentle next steps (low-risk general skincare habits; avoid aggressive active-ingredient prescriptions)
5. When to seek professional advice (persistent, painful, worsening, bleeding, infected-looking, or concerning changes)

Be cautious. If the image is unclear, say so rather than guessing. Never label the person or their skin as bad, unhealthy, or unattractive."""
    response = client.responses.create(
        model=model,
        store=False,
        input=[{
            "role": "user",
            "content": [
                {"type": "input_text", "text": prompt},
                {"type": "input_image", "image_url": data_url, "detail": "high"},
            ],
        }],
    )
    return response.output_text


def safe_chat_answer(question, profile=None, history=None):
    """Catalogue-grounded AI response. Requires an API key and OpenAI Python package.
    `history` (optional) is a list of recent {"role","content"} turns so the
    assistant can follow up on earlier questions."""
    from openai import OpenAI
    catalogue_excerpt = []
    for p in PRODUCTS:
        catalogue_excerpt.append({
            "brand": p.get("brand"),
            "product": p.get("product"),
            "category": p.get("category"),
            "ingredients": p.get("ingredients"),
            "skin_type_guidance": p.get("skin_type"),
        })
    context = json.dumps(catalogue_excerpt, ensure_ascii=False)
    profile_text = json.dumps(profile or {}, ensure_ascii=False)
    client = OpenAI(api_key=get_openai_api_key())
    model = os.getenv("SKINKITA_CHAT_MODEL", os.getenv("JELITA_CHAT_MODEL", "gpt-5.5"))
    messages = [{
        "role": "system",
        "content": (
            "You are SkinKita AI Assistant, a cautious skincare education assistant. "
            "Use the supplied catalogue as the ONLY source for product-specific facts. "
            "Recommend only Malaysian products listed in this catalogue. Never invent products, "
            "ingredients, prices, concentrations, ratings, or claims. If a field says 'Not provided' "
            "or is absent, say the information is unavailable. You may explain general skincare concepts, "
            "but clearly distinguish general education from catalogue facts. Do not diagnose diseases, "
            "prescribe treatment, or claim certainty from selfies. Flag uncertainty and advise professional "
            "assessment for severe, persistent, painful or worsening symptoms. Avoid giving medical advice. "
            "Keep answers concise and well structured, using short paragraphs or bullet points. "
            f"User profile, if supplied: {profile_text}. Catalogue data: {context}"
        ),
    }]
    for turn in (history or [])[-6:]:
        if turn.get("role") in ("user", "assistant") and turn.get("content"):
            messages.append({"role": turn["role"], "content": str(turn["content"])})
    messages.append({"role": "user", "content": question})
    response = client.responses.create(model=model, store=False, input=messages)
    return response.output_text


# ===========================================================================
# PROGRESS STORAGE (per-visitor session only — unchanged behaviour)
# ===========================================================================
PROGRESS_METRICS = ["Blemishes", "Redness", "Oiliness", "Dryness", "Dark spots", "Texture"]
PROGRESS_COLUMNS = ["blemishes", "redness", "oiliness", "dryness", "dark_spots", "texture"]


def init_progress_db():
    """Initialise per-visitor progress storage in Streamlit session state.

    This avoids putting one visitor's skin notes/photos into a shared server-side
    SQLite database. Records are temporary and may disappear when the session ends.
    """
    if "skinkita_progress_records" not in st.session_state:
        st.session_state["skinkita_progress_records"] = []


def save_progress_record(record_date, ratings, routine_notes, general_notes, photo_bytes=None):
    init_progress_db()
    record = {
        "record_date": str(record_date),
        "blemishes": ratings["Blemishes"],
        "redness": ratings["Redness"],
        "oiliness": ratings["Oiliness"],
        "dryness": ratings["Dryness"],
        "dark_spots": ratings["Dark spots"],
        "texture": ratings["Texture"],
        "routine_notes": routine_notes,
        "general_notes": general_notes,
        "photo": photo_bytes,
    }
    st.session_state["skinkita_progress_records"].append(record)


def load_progress_records():
    init_progress_db()
    visible_fields = ["record_date"] + PROGRESS_COLUMNS + ["routine_notes", "general_notes"]
    records = st.session_state["skinkita_progress_records"]
    return pd.DataFrame([{k: r.get(k) for k in visible_fields} for r in records], columns=visible_fields).sort_values(
        "record_date", ascending=False, ignore_index=True
    ) if records else pd.DataFrame(columns=visible_fields)


# ===========================================================================
# RECOMMENDATION / ROUTINE LOGIC (preserved)
# ===========================================================================
def split_avoid_terms(avoid_text):
    return [x.strip().lower() for x in re.split(r"[,;]", avoid_text or "") if x.strip()]


def routine_candidates(profile):
    """Return catalogue-backed routine candidates, with conservative category selection."""
    candidates = {k: [] for k in ["Cleanser", "Toner / essence", "Serum / treatment", "Moisturiser", "Sunscreen"]}
    avoid_terms = split_avoid_terms(profile.get("avoid", ""))
    for product in PRODUCTS:
        role = get_product_role(product)
        if role not in candidates:
            continue
        score, matched = score_product(
            product, profile.get("skin_type", "Not sure"),
            profile.get("concerns", []), profile.get("sensitivity", "Not sure"),
            profile.get("budget", ""),
        )
        blob = normalize(product.get("product", "") + " " + product.get("ingredients", ""))
        if any(term in blob for term in avoid_terms):
            continue
        if profile.get("sensitivity") == "Very sensitive" and any(
            x in blob for x in ["glycolic acid", "aha", "bha", "retinol", "peeling", "exfoliat"]
        ):
            score -= 5
        candidates[role].append((score, product, matched))
    for role in candidates:
        candidates[role].sort(key=lambda item: item[0], reverse=True)
    return candidates


def rank_recommendations(result):
    """Questionnaire-based ranking (same scoring as the original app)."""
    avoid_terms = split_avoid_terms(result.get("avoid", ""))
    ranked = []
    for p in PRODUCTS:
        score, matched = score_product(p, result["skin_type"], result["concerns"], result["sensitivity"], result["budget"])
        blob = normalize(p["product"] + " " + p["ingredients"])
        if result["breakouts"] == "Frequently" and any(k in blob for k in ["acne", "blemish", "salicylic", "sulfur", "pore"]):
            score += 2
        if avoid_terms and any(t in blob for t in avoid_terms):
            continue
        if score > 0:
            ranked.append((score, p, matched))
    ranked.sort(key=lambda x: x[0], reverse=True)
    return ranked


def entry_for(product):
    """Find the enriched entry for a raw product dict."""
    for e in ENTRIES:
        if e["brand"] == product.get("brand") and e["product"] == product.get("product"):
            return e
    return dict(product, id=-1, ptype=get_product_type(product), ingr=ingredient_status(product))


# ===========================================================================
# STATE HELPERS
# ===========================================================================
PAGES = ["Home", "Product Directory", "Ingredient Explorer", "AI Skin Analysis", "Skincare Routine",
         "Product Comparison", "Skin Progress Tracker", "SkinKita AI Assistant", "Sunscreen Reminder"]
PAGE_ICONS = {
    "Home": ":material/home:", "Product Directory": ":material/storefront:",
    "Ingredient Explorer": ":material/science:", "AI Skin Analysis": ":material/face:",
    "Skincare Routine": ":material/routine:", "Product Comparison": ":material/compare_arrows:",
    "Skin Progress Tracker": ":material/monitoring:", "SkinKita AI Assistant": ":material/forum:",
    "Sunscreen Reminder": ":material/wb_sunny:",
}
ss = st.session_state
ss.setdefault("nav", "Home")
ss.setdefault("compare_ids", [])

DIR_DEFAULTS = {
    "dir_query": "", "dir_brands": [], "dir_types": [], "dir_skin": "Any", "dir_concerns": [],
    "dir_ingredient": "", "dir_info": "Any", "dir_sort": "Recommended order", "dir_all_types": True,
    "dir_page": 1, "dir_per_page": 12,
}
for _k, _v in DIR_DEFAULTS.items():
    ss.setdefault(_k, _v if not isinstance(_v, list) else list(_v))


def _sync(widget_key, state_key, reset_page):
    ss[state_key] = ss[widget_key]
    if reset_page:
        ss["dir_page"] = 1


def bound(widget, label, key, reset_page=False, **kwargs):
    """Render a widget whose value survives page switches (Streamlit removes
    state for widgets that are not drawn on a run)."""
    wkey = "w_" + key
    options = kwargs.get("options")
    value = ss.get(key)
    if options is not None:
        opts = list(options)
        if isinstance(value, list):
            value = [v for v in value if v in opts]
        elif value not in opts:
            value = opts[0]
        ss[key] = value
    ss[wkey] = value
    return widget(label, key=wkey, on_change=_sync, args=(wkey, key, reset_page), **kwargs)


def go(page, **state):
    """Navigation callback used by buttons across the app."""
    for k, v in state.items():
        ss[k] = v
    ss["nav"] = page


def go_directory(**filters):
    state = {k: (list(v) if isinstance(v, list) else v) for k, v in DIR_DEFAULTS.items()}
    state.update(filters)
    go("Product Directory", **state)


def toggle_compare(pid):
    ids = list(ss.get("compare_ids", []))
    if pid in ids:
        ids.remove(pid)
    elif len(ids) >= 4:
        ss["_compare_full"] = True
        return
    else:
        ids.append(pid)
    ss["compare_ids"] = ids


# ===========================================================================
# PRODUCT IMAGES
# Official product photos, linked from each brand's own online store. A product
# without a verified photo shows a neutral illustration of its product TYPE,
# never a stand-in photo. More photos can be added without touching code:
# put rows in product_images.csv (brand,product,image_url) next to app.py.
# ===========================================================================
_TG = "https://cdn.shopify.com/s/files/1/0638/0191/7509/files/"
_LUMI = "https://cdn.shopify.com/s/files/1/0268/4026/8987/"
_CD = "https://cdn.shopify.com/s/files/1/0767/0382/6161/files/"
_KY = "https://cdn.shopify.com/s/files/1/0732/9372/6002/files/"
_NU = "https://cdn.shopify.com/s/files/1/0887/0268/1456/files/"
PRODUCT_IMAGES = {
    ("Tatagaltier", "Cella Grail Cleansing Gel"): _TG + "1_43c9ec7b-3166-49ab-a76e-66d2011702f2.png?v=1787712167",
    ("Tatagaltier", "Cherpaire Cleansing Balm"): _TG + "1_c77c28b5-891c-4e52-8e86-c061cf241c00.png?v=1787713759",
    ("Tatagaltier", "Peach Plump Hydrating Toner"): _TG + "1_dbd21327-06a1-4443-bd80-5d50199d4d93.png?v=1787546246",
    ("Tatagaltier", "Bulaney Treatment Essence"): _TG + "12_23d77748-9051-4a10-8b38-4404c9f762f8.png?v=1788836002",
    ("Tatagaltier", "Honey Milky Treatment Essence"): _TG + "1_b9c23d3d-1595-48d9-b1cd-0712d9b9179d.png?v=1787543145",
    ("Tatagaltier", "Celaney Fortifying Serum"): _TG + "1_ba1a29fb-6e26-4950-98ac-ffc31ceebf75.png?v=1787710424",
    ("Tatagaltier", "Beca Peptide Hydrating Ampoule"): _TG + "1_7f4bc212-7c87-45f7-855e-08da01f783d9.png?v=1787301019",
    ("Tatagaltier", "Bertine Moisturising Gel Cream"): _TG + "1_22f163af-09e9-4aff-83b2-e0164ad848de.png?v=1787563166",
    ("Tatagaltier", "Sunny Seamless Sun Shield"): _TG + "1_777b30b9-480c-43fb-ba18-637f3705ad74.png?v=1787715775",
    ("Tatagaltier", "Copiney Peptide Collagen Mask"): _TG + "1_5682e511-2821-405b-a2ae-1fb8acad4ca0.png?v=1787304563",
    ("Lumi Skincare", "Cactus Calming Milk Cleanser"): _LUMI + "products/8_6a215c44-da90-44bb-8da6-e5abc847d67d.png?v=1662983068",
    ("Lumi Skincare", "Cactus Gentle Jelly Cleanser"): _LUMI + "products/1_8d070d73-5375-4bf1-96cc-dc08c1874ffa.png?v=1662983378",
    ("Lumi Skincare", "Matcha Supergrain Pack Cleanser"): _LUMI + "files/EVG-White-BG-NEW_2x_076d3b3c-65e8-4fb0-92f9-6e56dd32a1e7.png?v=1795149534",
    ("Lumi Skincare", "Bright Me Up Vitamin Mist"): _LUMI + "files/1_1948cc3b-d58b-45cf-beb9-9fcc99846ab9.png?v=1763100523",
    ("Lumi Skincare", "Bright Me Up Vitamin Jelly Mist"): _LUMI + "files/1.EVGNEW_5c9cf7a9-fdff-4257-b87f-cd8982e126f8.png?v=1784785795",
    ("Lumi Skincare", "Peony Dewy Brightening Essence"): _LUMI + "files/PeonyEssence.png?v=1730189495",
    ("Lumi Skincare", "Vitamin Glow Super Serum"): _LUMI + "files/VGSS30ml_93816a62-54fd-496d-a4e7-e3379b440ce3.png?v=1721283998",
    ("Lumi Skincare", "Hyaluronic Boost Super Serum"): _LUMI + "files/KV_FebWebListing_woNEW_HBSS.png?v=1711335130",
    ("Lumi Skincare", "Cica Calming Super Serum"): _LUMI + "files/KV_FebWebListing_woNEW_CCSS.png?v=1711335092",
    ("Lumi Skincare", "Matcha Supergrain Bubble Serum"): _LUMI + "files/1.EVGNEW.png?v=1792646332",
    ("Lumi Skincare", "Bakuchiol Skydew Cloud Moisturizer"): _LUMI + "files/11_21901b57-960b-4f2d-9c69-65e226d9736b.png?v=1721322889",
    ("Lumi Skincare", "Peony Renewal Soft Cream"): _LUMI + "files/PeonySoftCream.png?v=1730189499",
    ("Lumi Skincare", "Cooling Clarity Emulsion"): _LUMI + "files/1.EVGwithoutNEW_dbe4ab3c-cc65-48fe-a89e-7abd5c8647c9.png?v=1778144019",
    ("Lumi Skincare", "Cica Calming Moisture Mask"): _LUMI + "files/CCMM.png?v=1750348813",
    ("Lumi Skincare", "Hydra Collagen Mask (Repair + Renew)"): _LUMI + "files/MarchWebListing_HydroglowAward_25_OriSize.png?v=1741160428",
    ("Lumi Skincare", "Hydra Collagen Mask (Brighten + Smooth)"): _LUMI + "files/4_e7105d36-50b1-4eea-8510-559293a198a1.png?v=1763100760",
    ("Lumi Skincare", "PDRN Peptide Intense Repair Moisture Mask"): _LUMI + "files/1.MMPDRN.png?v=1778144234",
    ("Lumi Skincare", "PDRN Collagen Lifting Mask"): _LUMI + "files/1.LiftingMaskPDRN.png?v=1778144327",
    ("Lumi Skincare", "Multi-Peptide Reviving Hydrogel Eye Mask"): _LUMI + "files/Multi-PeptideRevivingHydrogelEyeMask_Award_25917b14-982b-45e7-9b34-e7eb1a000924.png?v=1756830521",
    ("Lumi Skincare", "Avocado Nourishing Hydrogel Eye Mask"): _LUMI + "files/3_7e756977-4dd4-4650-a3f1-1120b536b345.png?v=1763100714",
    ("Lumi Skincare", "Peony Revival Eye Serum"): _LUMI + "files/2_2ea2a4d8-04f1-430e-ad9c-9d21d8e6aa95.png?v=1763100615",
    ("Lumi Skincare", "Vitamin Glow Mineral Sunscreen SPF50 PA++++"): _LUMI + "files/12_250bd2d2-570c-4ab1-a955-45118d888ec5.png?v=1721322831",
    ("Lumi Skincare", "Vitamin Glow Tinted Mineral Sunscreen SPF50 PA++++"): _LUMI + "files/1.EVG_Award.png?v=1797996743",
    ("Cosmoderm", "Niacinamide Salicylic Acid Soothing Cream Cleanser"): _CD + "Website_NSA-Soothing-Cream-Cleanser.jpg?v=1786690683",
    ("Cosmoderm", "Natural Glow & Revive Facial Cleanser"): _CD + "NC_WebsiteThumbnail-03.jpg?v=1765177933",
    ("Cosmoderm", "Natural Balance & Treat Facial Cleanser"): _CD + "NC_WebsiteThumbnail-01.jpg?v=1765177916",
    ("Cosmoderm", "Natural Hydrate & Nourish Facial Cleanser"): _CD + "NC_WebsiteThumbnail-05.jpg?v=1765177885",
    ("Cosmoderm", "Vitamin E Creamy Foam Cleanser"): _CD + "VitaminE_WebsiteThumbnail_CreamFoamCleanser1.jpg?v=1774325729",
    ("Cosmoderm", "Glow-C Brightening Cleansing Foam"): _CD + "VitaminC_WebsiteThumbnail_CleansingFoam.jpg?v=1774334206",
    ("Cosmoderm", "Glow-C Detox Cleansing Gel"): _CD + "VitaminC_WebsiteThumbnail_CleansingGel1.jpg?v=1774333883",
    ("Cosmoderm", "Micellar Gel 4-in-1 Soothe & Hydrate"): _CD + "MicellarThumbnail-07.jpg?v=1773903703",
    ("Cosmoderm", "Glow-C Radiance Toning Essence 500mg"): _CD + "VitaminC_WebsiteThumbnail_Toner1.jpg?v=1774333679",
    ("Cosmoderm", "GlowRevive BioPeel+ Clear Pad"): _CD + "Glow_Revive_Thumbnail_Glow_1.jpg?v=1773905011",
    ("Cosmoderm", "PoreFix Repair BioPeel+ Clear Pad"): _CD + "Glow_Revive_Thumbnail_Pores_1.jpg?v=1773904936",
    ("Cosmoderm", "Niacinamide Salicylic Acid 28 Days Boosting Serum"): _CD + "Website_-NSA-28Days-Boosting-Serum-01.jpg?v=1786690208",
    ("Cosmoderm", "Niacinamide Hydra Bright Serum"): _CD + "NSA_ThumbnailWebsite_HydraSerum.jpg?v=1774343976",
    ("Cosmoderm", "Hyaluronic Acid Essential Hydrating Serum"): _CD + "Website_-Essential-Hydrating-Serum-01.jpg?v=1784010452",
    ("Cosmoderm", "Glow-C Super Boosting Serum 10% (Vitamin C + ActivCare)"): _CD + "VitaminC_WebsiteThumbnail_Serum1.jpg?v=1774331830",
    ("Cosmoderm", "Luminous A Reverse Aging Elixir"): _CD + "LA_Thumbnail_AgingElixir.jpg?v=1774338024",
    ("Cosmoderm", "Luminous A Dark Spot Corrector Emulsion"): _CD + "LA_Thumbnail_DarkSpot.jpg?v=1774338464",
    ("Cosmoderm", "Tea Tree Oil AcneCare Gel Serum Moisturiser"): _CD + "AcneCare-Gel-Serum-Mosituriser-01-_Website.png?v=1780027696",
    ("Cosmoderm", "Niacinamide Salicylic Acid ZeroBumps Gel Serum Moisturiser"): _CD + "Website_-ZeroBumps-Gel-Serum-Mosituriser-01.jpg?v=1786689403",
    ("Cosmoderm", "Hyaluronic Acid FrostRenew Gel Serum Moisturiser"): _CD + "FrostRenew-Gel-Serum-Mosituriser-01-_Website_746566ae-0fb0-4419-8c29-eb26a3978d59.png?v=1784010395",
    ("Cosmoderm", "Niacinamide Salicylic Acid Balancing Gel-Cream Moisturiser"): _CD + "Website_NSA-Moisturiser-01.jpg?v=1786691302",
    ("Cosmoderm", "Hyaluronic Acid All-Day Hydrating Moisturiser"): _CD + "Website_-All-day-Hydrating-Moisturiser-01.jpg?v=1784010613",
    ("Cosmoderm", "Niacinamide Salicylic Acid Lightening Day Cream SPF50"): _CD + "Website_-NSA-Day-Cream-01.jpg?v=1786689987",
    ("Cosmoderm", "Luminous A Youth Freeze Serum Cream"): _CD + "LA__Thumbnail_YouthFreezeSerum.jpg?v=1774930532",
    ("Cosmoderm", "Vitamin E Moisturising Cream 1,000 I.U."): _CD + "VitaminE_WebsiteThumbnail_Moisturising1.jpg?v=1774324701",
    ("Cosmoderm", "Vitamin E Intensive Moisturising Cream 3,000 I.U."): _CD + "VitaminE_WebsiteThumbnail_Moisturising30001.jpg?v=1774322782",
    ("Cosmoderm", "Glow-C Brightening UV Shield"): _CD + "VitaminC_WebsiteThumbnail_UVShield1.jpg?v=1774332663",
    ("Cosmoderm", "Luminous A Day Cream SPF50 PA+++"): _CD + "LA_Thumbnail_DayCreamSPF.jpg?v=1774339153",
    ("Kaymaan", "BluMarine Moisturizing Cream"): _KY + "31.png?v=1770711020",
    ("Kaymaan", "Suntella UV Milk SPF50+ PA++++"): _KY + "13_95bd928f-7440-4eaa-a4fc-7d0b1d258978.png?v=1776786853",
    ("Kaymaan", "HoneyGlo Facial Exfoliant"): _KY + "50_4d6c05c7-32e8-402e-bf78-6b035f212898.png?v=1767343054",
    ("Kaymaan", "Skintella Moisturizing Gel"): _KY + "7_003a2a37-7987-459c-9893-ab26ff94f108.png?v=1760426914",
    ("Kaymaan", "Skintella Repairing Serum"): _KY + "59_7e7cb258-235c-4daa-abf1-a13991e33405.png?v=1760427404",
    ("Nuuha", "Mugwort Hydra Bright Gentle Daily Foam Cleanser"): _NU + "Ecommerce_1_V5-03.jpg?v=1785212337",
    ("Nuuha", "6% AHA BHA Gentle Pore & Acne Care Toner"): _NU + "Ecommerce_1_V5-12.jpg?v=1785212337",
    ("Nuuha", "12% AHA BHA Intensive Pore & Acne Control Toner"): _NU + "Ecommerce_1_V5-11.jpg?v=1785212337",
    ("Nuuha", "10X Soothing Complex Hyper Relief Serum"): _NU + "Ecommerce_1_V5-06.jpg?v=1785212337",
    ("Nuuha", "4X Brightening Complex Advanced Glow Serum"): _NU + "Ecommerce_1_V5-05.jpg?v=1785212337",
    ("Nuuha", "7X Peptide Ultimate Glass Skin Moisturiser"): _NU + "Ecommerce_1_V5-01.jpg?v=1785212337",
    ("Nuuha", "4 in 1 Bright Ultimate Korean Water Mist"): _NU + "Ecommerce_1_V5-04.jpg?v=1785212337",
    ("Nuuha", "Ultra Glow Brightening Serum Sunscreen SPF50+ PA++++"): _NU + "Ecommerce_1_V5-07.jpg?v=1785212337",
    ("Nuuha", "Pro PDRN Collagen-Peptide Advanced Glass Skin Brightening Hydrogel Mask"): _NU + "Ecommerce_1_V5-20.jpg?v=1785212337",
}


def _load_image_csv():
    """Optional extra photos: product_images.csv with columns brand,product,image_url."""
    import csv
    path = os.path.join(os.path.dirname(os.path.abspath(globals().get("__file__", "app.py"))), "product_images.csv")
    if not os.path.exists(path):
        return
    try:
        with open(path, newline="", encoding="utf-8-sig") as fh:
            for row in csv.DictReader(fh):
                brand = (row.get("brand") or "").strip()
                name = (row.get("product") or "").strip()
                url = (row.get("image_url") or "").strip()
                if brand and name and url.startswith("https://"):
                    PRODUCT_IMAGES[(brand, name)] = url
    except Exception:
        pass  # a malformed CSV must never break the app


_load_image_csv()

# Simple line illustrations of product TYPES (not of any specific product).
_TYPE_ART = {
    "tube": '<rect x="34" y="18" width="32" height="56" rx="6"/><rect x="40" y="74" width="20" height="10" rx="2"/><path d="M38 28h24"/>',
    "bottle": '<rect x="32" y="34" width="36" height="50" rx="8"/><rect x="42" y="20" width="16" height="14" rx="2"/><path d="M40 52h20M40 60h14"/>',
    "dropper": '<rect x="34" y="42" width="32" height="42" rx="7"/><rect x="42" y="30" width="16" height="12" rx="2"/><path d="M50 30V16"/><ellipse cx="50" cy="14" rx="6" ry="4"/>',
    "jar": '<rect x="26" y="46" width="48" height="34" rx="8"/><rect x="24" y="36" width="52" height="12" rx="4"/><path d="M36 62h28"/>',
    "pump": '<rect x="34" y="40" width="32" height="44" rx="7"/><rect x="44" y="30" width="12" height="10"/><path d="M50 30V22h14"/>',
    "mask": '<path d="M30 24c10-6 30-6 40 0v34c0 14-10 24-20 24S30 72 30 58z"/><circle cx="42" cy="44" r="4"/><circle cx="58" cy="44" r="4"/><path d="M44 64c4 3 8 3 12 0"/>',
    "eye": '<path d="M24 50c10-14 42-14 52 0-10 14-42 14-52 0z"/><circle cx="50" cy="50" r="7"/>',
    "sun": '<rect x="34" y="34" width="32" height="50" rx="6"/><circle cx="50" cy="20" r="6"/><path d="M50 8v3M50 29v3M38 20h3M59 20h3M41 11l2 2M57 27l2 2M41 29l2-2M57 13l2-2"/>',
}
_TYPE_TO_ART = {
    "Cleanser": "tube", "Toner / essence": "bottle", "Serum / treatment": "dropper", "Moisturiser": "jar",
    "Sunscreen": "sun", "Exfoliant": "pump", "Mask": "mask", "Spot treatment": "tube", "Eye care": "eye",
    "Facial oil": "dropper", "Range / set": "bottle", "Other": "bottle",
}


def product_image_url(e):
    return PRODUCT_IMAGES.get((e["brand"], e["product"]))


def product_visual(e, size="card"):
    art = _TYPE_ART[_TYPE_TO_ART.get(e["ptype"], "bottle")]
    svg = (f'<svg viewBox="0 0 100 100" fill="none" stroke="currentColor" stroke-width="2.2" '
           f'stroke-linecap="round" stroke-linejoin="round">{art}</svg>')
    url = product_image_url(e)
    photo = f'<div class="jl-pimg-photo" style="background-image:url(\'{esc(url)}\')"></div>' if url else ""
    label = "" if url else f'<span class="jl-pimg-tag">{esc(e["ptype"])}</span>'
    inner = photo if url else f'<div class="jl-pimg-art">{svg}</div>'
    return f'<div class="jl-pimg {size}">{inner}{label}</div>'


# ===========================================================================
# PRODUCT UI COMPONENTS
# ===========================================================================
@st.dialog("Product details", width="large")
def product_dialog(pid):
    e = ENTRIES[pid]
    render_html(f"""
    {product_visual(e, "big")}
    <div class="jl-pcard-head" style="margin-top:.9rem">
      <div>
        <div class="jl-pcard-brand">{esc(e['brand'])}</div>
        <div class="jl-pcard-name" style="min-height:0;font-size:1.6rem">{esc(e['product'])}</div>
        {chips([e['ptype']])}{chips(['Catalogue category: ' + e['category']], 'neutral')}
        {chips([INGREDIENT_STATUS_LABEL[e['ingr']]], 'ok' if e['ingr'] == 'full' else ('warn' if e['ingr'] == 'none' else 'neutral'))}
      </div>
    </div>""")
    st.markdown("##### Skin-type guidance")
    st.write(e["skin_type"] if e["skin_type"] else "Not specified in the catalogue.")
    st.markdown("##### Ingredients")
    if e["ingr"] == "none":
        notice("<b>Ingredients are not provided in the SkinKita catalogue for this product.</b> "
               "Please check the official packaging or the brand's website before use.")
    else:
        st.write(e["ingredients"])
    known = recognised_ingredients(e["ingredients"]) if e["ingr"] != "none" else []
    if known:
        st.markdown("##### Recognised ingredients")
        for key, desc in known:
            st.markdown(f"**{key.title()}** — {desc}")
        st.caption("General cosmetic roles only. Effects depend on concentration and the full formulation.")
    concerns = concern_matches(e, CONCERNS)
    if concerns:
        st.markdown("##### Concern keywords found in the catalogue text")
        render_html(chips(concerns))
    others = [x["product"] for x in ENTRIES if x["brand"] == e["brand"] and x["id"] != pid][:4]
    if others:
        st.caption(f"More from {e['brand']}: " + " · ".join(others))
    in_cmp = pid in ss.get("compare_ids", [])
    st.button("Remove from comparison" if in_cmp else "Add to comparison", key=f"dlg_cmp_{pid}",
              on_click=toggle_compare, args=(pid,), icon=":material/compare_arrows:")
    if product_image_url(e):
        st.caption("Product photo from the brand's official online store. Information shown exactly as recorded in "
                   "the SkinKita catalogue. Verify against current packaging.")
    else:
        st.caption("No official photo yet: the picture is an illustration of the product type. Information shown "
                   "exactly as recorded in the SkinKita catalogue. Verify against current packaging.")


def product_card(product, ctx, matched=None, reasons=None, show_text=True):
    """Compact product card with Details + Compare actions."""
    e = product if "ptype" in product else entry_for(product)
    pid = e["id"]
    with st.container(border=True):
        badges = chips([e["ptype"]], "neutral")
        badges += chips([INGREDIENT_STATUS_LABEL[e["ingr"]]], "outline")
        why = ""
        if reasons or matched:
            why = '<div style="margin-top:.35rem">' + chips(list(reasons or []) + list(matched or [])) + "</div>"
        body = ""
        if show_text:
            if e["ingr"] == "none":
                txt = "Ingredient information not provided in the catalogue. " + (e["skin_type"] or "")
            else:
                txt = e["ingredients"]
            txt = txt.strip()
            if len(txt) > 150:
                txt = txt[:147].rsplit(" ", 1)[0] + "…"
            body = f'<div class="jl-pcard-text">{esc(txt)}</div>'
        render_html(f"""
        {product_visual(e)}
        <div class="jl-pcard-head" style="margin-top:.75rem">
          <div style="min-width:0">
            <div class="jl-pcard-brand">{esc(e['brand'])}</div>
            <div class="jl-pcard-name">{esc(e['product'])}</div>
          </div>
        </div>
        <div>{badges}</div>{why}{body}""")
        if pid >= 0:
            a, b = st.columns(2)
            if a.button("Details", key=f"det_{ctx}_{pid}", icon=":material/info:"):
                product_dialog(pid)
            in_cmp = pid in ss.get("compare_ids", [])
            b.button("Added" if in_cmp else "Compare", key=f"cmp_{ctx}_{pid}",
                     icon=":material/check:" if in_cmp else ":material/add:",
                     on_click=toggle_compare, args=(pid,), type="primary" if in_cmp else "secondary")


def product_grid(items, ctx, cols=3, matched_map=None, reasons_map=None):
    for start in range(0, len(items), cols):
        row = st.columns(cols)
        for col, item in zip(row, items[start:start + cols]):
            with col:
                pid = item["id"] if "id" in item else entry_for(item)["id"]
                product_card(item, ctx,
                             matched=(matched_map or {}).get(pid),
                             reasons=(reasons_map or {}).get(pid))


def compare_full_toast():
    if ss.pop("_compare_full", False):
        st.toast("You can compare up to 4 products. Remove one first.", icon=":material/info:")


# ===========================================================================
# SIDEBAR
# ===========================================================================
with st.sidebar:
    render_html("""
    <div style="padding:.3rem 0 .6rem 0">
      <div class="jl-side-brand">SkinKita</div>
      <div class="jl-side-tag">Smart Skincare, Proudly Local</div>
    </div>""")
    page = st.radio("Navigate", PAGES, key="nav", label_visibility="collapsed",
                    format_func=lambda p: f"{PAGE_ICONS.get(p, '')}  {p}")
    st.divider()
    prof = ss.get("skin_result")
    prof_line = (f"<b>Skin profile:</b> {esc(prof['skin_type'])} skin" if prof
                 else "<b>No skin profile yet.</b> Take the AI Skin Analysis to personalise results.")
    n_cmp = len(ss.get("compare_ids", []))
    render_html(f"""
    <div class="jl-side-card">{prof_line}<br><b>Compare list:</b> {n_cmp} of 4 selected</div>
    <div class="jl-muted" style="margin-top:.8rem">{len(PRODUCTS)} catalogue entries · {len(BRANDS)} Malaysian brands</div>""")

compare_full_toast()
if ss.get("_flash"):
    st.toast(ss.pop("_flash"), icon=":material/check:")


# ===========================================================================
# PAGES
# ===========================================================================
# Royalty-free stock photography from Unsplash (https://unsplash.com/license),
# loaded from Unsplash's image CDN. Every image sits on top of a soft gradient,
# so the layout still looks finished if an image cannot load. The photos are
# decorative only: none of them shows or represents a catalogue product.
def unsplash(photo_id, w=900):
    return f"https://images.unsplash.com/{photo_id}?auto=format&fit=crop&w={w}&q=70"


HOME_IMG = {
    "hero_her": "photo-1728727217834-b190862837a3",
    "hero_him": "photo-1775127741091-cb7c89cedc78",
    "her": "photo-1728727267814-792db55ce678",
    "him": "photo-1715702130909-a5b2942a411b",
    "analysis": "photo-1552046122-03184de85e08",
    "ingredients": "photo-1785581778868-79100f7fe56c",
    "sun": "photo-1760754726350-87e1f1377e04",
    "Cleanser": "photo-1571166282548-c72c53fabbf3",
    "Toner / essence": "photo-1608571423902-eed4a5ad8108",
    "Serum / treatment": "photo-1620916297397-a4a5402a3c6c",
    "Moisturiser": "photo-1619451427882-6aaaded0cc61",
    "Sunscreen": "photo-1632127579802-ff69469091a4",
    "Exfoliant": "photo-1761864293811-d6e937225df4",
    "Mask": "photo-1585945037805-5fd82c2e60b1",
    "Eye care": "photo-1597826322461-9b11d306d08f",
}
FALLBACK_BG = "linear-gradient(135deg,#EFE4D4 0%,#DDC8AE 55%,#C7A987 100%)"
DARK_FADE = "linear-gradient(180deg,rgba(45,30,20,0) 38%,rgba(45,30,20,.78) 100%)"

SKIN_TIPS = [
    ("Patch test first", "Try a new product on a small area such as behind the ear or the inner arm for a day or two before using it on your face."),
    ("Sunscreen goes last", "In the morning, apply sunscreen as the final step of your routine and reapply when you are outdoors for long."),
    ("One new product at a time", "Introduce products one by one so you can tell what your skin likes and what it does not."),
    ("Read the full label", "Some catalogue entries list only key ingredients. Check the packaging for the complete list."),
]


def photo_bg(key, w=900, overlay=None):
    layers = ([overlay] if overlay else []) + [f"url('{unsplash(HOME_IMG[key], w)}')", FALLBACK_BG]
    return "background-image:" + ",".join(layers) + ";"


def page_home():
    counts = ingredient_counts()
    top_ings = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)[:8]
    top_brand = max(BRAND_COUNTS.items(), key=lambda kv: kv[1])
    brands_sorted = sorted(BRANDS, key=lambda x: -BRAND_COUNTS[x])

    # Announcement strip
    render_html(f"""
    <div class="sk-announce">
      <span>{len(BRANDS)} Malaysian brands</span><span class="dot">•</span>
      <span>{len(PRODUCTS)} catalogue entries</span><span class="dot">•</span>
      <span>Free for everyone</span><span class="dot">•</span>
      <span>Educational, never diagnostic</span>
    </div>""")

    # Hero: copy in a framed card, two-photo collage on the right
    left, right = st.columns([1, 1.05], gap="large")
    with left:
        render_html(f"""
        <div class="sk-hero-box">
          <div class="sk-tag">Malaysia's local skincare guide</div>
          <h1>Smart Skincare,<br><em>Proudly Local.</em></h1>
          <p>Discover Malaysian skincare for every skin and every person. See what is inside each product
          and build a routine that suits you, all from one verified catalogue.</p>
          <div class="sk-hero-stats">
            <div><b>{len(PRODUCTS)}</b><span>products</span></div>
            <div><b>{len(BRANDS)}</b><span>local brands</span></div>
            <div><b>{TYPE_COUNTS.get('Sunscreen', 0)}</b><span>sunscreens</span></div>
          </div>
        </div>""")
        c1, c2 = st.columns(2)
        c1.button("Start skin analysis", type="primary", icon=":material/face:",
                  on_click=go, args=("AI Skin Analysis",), key="hero_cta1")
        c2.button("Browse products", icon=":material/storefront:",
                  on_click=go_directory, key="hero_cta2")
    with right:
        render_html(f"""
        <div class="sk-collage">
          <div class="sk-col-a" style="{photo_bg('hero_her', 800)}"></div>
          <div class="sk-col-b" style="{photo_bg('hero_him', 800)}"></div>
          <div class="sk-float">
            <div class="k">Most-listed ingredient</div>
            <div class="v">{esc(top_ings[0][0])}</div>
            <div class="s">in {top_ings[0][1]} catalogue entries</div>
          </div>
        </div>""")

    # Trust badges in boxes
    render_html("""
    <div class="sk-badges">
      <div><span class="ic">✦</span><b>Malaysian brands only</b><p>Every product comes from a local brand.</p></div>
      <div><span class="ic">✓</span><b>No invented data</b><p>Details shown exactly as recorded in the catalogue.</p></div>
      <div><span class="ic">◐</span><b>For him and her</b><p>Skincare tools that work for every skin.</p></div>
      <div><span class="ic">♡</span><b>Non-diagnostic</b><p>Educational guidance, not medical advice.</p></div>
    </div>""")

    # Brand marquee
    names = "".join(f"<span>{esc(b)}</span><i>✦</i>" for b in brands_sorted)
    render_html(f'<div class="sk-marquee"><div class="sk-track">{names}{names}</div></div>')

    # Shop by category
    section_header("Shop by category", "Product types grouped from each product's name and catalogue category.")
    cats = ["Cleanser", "Toner / essence", "Serum / treatment", "Moisturiser",
            "Sunscreen", "Exfoliant", "Mask", "Eye care"]
    for row_start in (0, 4):
        cols = st.columns(4)
        for col, cat in zip(cols, cats[row_start:row_start + 4]):
            with col:
                render_html(f"""
                <div class="sk-cat" style="{photo_bg(cat, 600, DARK_FADE)}">
                  <div class="sk-cat-txt"><h4>{esc(cat)}</h4><span>{TYPE_COUNTS.get(cat, 0)} products</span></div>
                </div>""")
                st.button(f"Shop {cat.split(' /')[0].lower()}", key=f"cat_{cat}", on_click=go_directory,
                          kwargs={"dir_types": [cat]})

    # For him / for her
    section_header("Skincare for everyone", "Same catalogue, same tools. Your routine follows your skin, not your gender.")
    h1, h2 = st.columns(2, gap="medium")
    with h1:
        render_html(f"""
        <div class="sk-person" style="{photo_bg('her', 900, DARK_FADE)}">
          <div class="sk-glass"><div class="sk-tag light">For her</div>
          <h3>Glow on your own terms.</h3>
          <p>Find hydrating, brightening and soothing picks from local brands.</p></div>
        </div>""")
        st.button("Build my routine", key="home_her", on_click=go, args=("Skincare Routine",),
                  icon=":material/arrow_forward:")
    with h2:
        render_html(f"""
        <div class="sk-person" style="{photo_bg('him', 900, DARK_FADE)}">
          <div class="sk-glass"><div class="sk-tag light">For him</div>
          <h3>Simple steps, real results.</h3>
          <p>Start with a cleanser, moisturiser and sunscreen. Keep it easy.</p></div>
        </div>""")
        st.button("Take the skin analysis", key="home_him", on_click=go, args=("AI Skin Analysis",),
                  icon=":material/arrow_forward:")

    # Routine in steps (counts from the catalogue)
    section_header("Your routine in four steps", "Tap a step to see every catalogue product of that type.")
    steps = [("01", "Cleanse", "Cleanser", "Remove sunscreen, oil and dirt."),
             ("02", "Tone & prep", "Toner / essence", "Add a light layer of hydration."),
             ("03", "Treat & moisturise", "Moisturiser", "Target concerns, then lock in moisture."),
             ("04", "Protect", "Sunscreen", "Every morning, rain or shine.")]
    scols = st.columns(4)
    for col, (num, title, ptype, desc) in zip(scols, steps):
        with col:
            render_html(f"""
            <div class="sk-step"><div class="num">{num}</div><h4>{title}</h4><p>{desc}</p>
            <div class="cnt">{TYPE_COUNTS.get(ptype, 0)} {esc(ptype.lower())} products</div></div>""")
            st.button(f"View {title.split(' &')[0].lower()}", key=f"home_step_{num}", on_click=go_directory,
                      kwargs={"dir_types": [ptype]})

    # Shop by concern
    section_header("Shop by skin concern", "Matched on wording in each product's catalogue entry.")
    ccols = st.columns(3)
    for i, concern in enumerate(CONCERNS):
        ccols[i % 3].button(concern, key=f"concern_{i}", on_click=go_directory,
                            kwargs={"dir_concerns": [concern]}, icon=":material/arrow_forward:")

    # AI analysis editorial, text in a framed box
    st.write("")
    a, b = st.columns([1, 1.1], gap="large")
    with a:
        render_html(f'<div class="sk-edit-img" style="{photo_bg("analysis", 1000)}"></div>')
    with b:
        render_html("""
        <div class="sk-box">
          <div class="sk-tag">AI Skin Analysis</div>
          <h2>Get to know your skin in about a minute.</h2>
          <p>Answer six quick questions and, if you like, add a selfie for AI-generated cosmetic observations.
          SkinKita then suggests catalogue products whose listed information matches your answers.</p>
          <div class="sk-checks">
            <div><b>1</b> Optional selfie, sent only with your consent</div>
            <div><b>2</b> Six questions about how your skin feels and reacts</div>
            <div><b>3</b> Product matches and a ready AM/PM routine</div>
          </div>
          <p class="fine">Educational only. SkinKita never diagnoses skin conditions.</p>
        </div>""")
        st.button("Begin analysis", type="primary", icon=":material/arrow_forward:", on_click=go,
                  args=("AI Skin Analysis",), key="home_ai")

    # Ingredient spotlight: text in a glass box over the photo
    st.write("")
    pills = "".join(f'<span class="sk-pill">{esc(n)} <em>{c}</em></span>' for n, c in top_ings)
    render_html(f"""
    <div class="sk-band" style="{photo_bg('ingredients', 1600)}">
      <div class="sk-glass wide">
        <div class="sk-tag">Ingredient spotlight</div>
        <h2>Know what is inside before you buy.</h2>
        <p>The ingredients mentioned most often across the {WITH_INGREDIENTS} catalogue entries that list them.</p>
        <div class="sk-pills">{pills}</div>
      </div>
    </div>""")
    st.button("Explore ingredients", icon=":material/science:", on_click=go,
              args=("Ingredient Explorer",), key="home_ing")

    # Skin tips
    section_header("Good skin habits", "General tips for everyday care. Not medical advice.")
    tcols = st.columns(4)
    for col, (title, text) in zip(tcols, SKIN_TIPS):
        col.markdown(f'<div class="sk-tip"><div class="q">“</div><h4>{esc(title)}</h4><p>{esc(text)}</p></div>',
                     unsafe_allow_html=True)

    # Brands
    section_header("Shop Malaysian brands", f"All {len(BRANDS)} brands in the catalogue. Largest range: {top_brand[0]}.")
    bcols = st.columns(4)
    for i, brand in enumerate(brands_sorted):
        bcols[i % 4].button(f"{brand} · {BRAND_COUNTS[brand]}", key=f"brand_{i}", on_click=go_directory,
                            kwargs={"dir_brands": [brand]})

    # Sunscreen banner
    st.write("")
    render_html(f"""
    <div class="sk-sun" style="{photo_bg('sun', 1600)}">
      <div class="sk-glass dark">
        <div class="sk-tag light">Malaysian sun, every day</div>
        <h2>Never forget to reapply.</h2>
        <p>Set a sunscreen reminder and browse the {TYPE_COUNTS.get('Sunscreen', 0)} SPF products in the catalogue.</p>
      </div>
    </div>""")
    c = st.columns([1, 1, 2])
    c[0].button("Set a reminder", type="primary", icon=":material/alarm:", on_click=go,
                args=("Sunscreen Reminder",), key="home_sun")
    c[1].button("Shop sunscreens", icon=":material/wb_sunny:", on_click=go_directory,
                kwargs={"dir_types": ["Sunscreen"]}, key="home_sun2")

    # Tools
    section_header("Everything in SkinKita", "Tools that work together around your skin profile.")
    features = [
        ("Product Directory", "search", "Search and filter every catalogue entry by brand, type, skin type and concern."),
        ("Ingredient Explorer", "flask", "See which local products mention an ingredient and what it generally does."),
        ("Product Comparison", "scale", "Compare up to four products side by side, including ingredient overlap."),
        ("Skin Progress Tracker", "chart", "Log how your skin looks over time and view your own trends."),
        ("SkinKita AI Assistant", "chat", "Ask questions answered from the SkinKita catalogue."),
        ("Sunscreen Reminder", "sun", "A live countdown that nudges you to reapply sunscreen."),
    ]
    fcols = st.columns(3)
    for i, (name, ic, desc) in enumerate(features):
        with fcols[i % 3]:
            render_html(f'<div class="jl-feature">{icon(ic)}<h4>{esc(name)}</h4><p>{esc(desc)}</p></div>')
            st.button("Open", key=f"feat_{i}", on_click=go, args=(name,), icon=":material/arrow_forward:")

    # FAQ
    section_header("Frequently asked questions")
    faqs = [
        ("Is SkinKita free?", "Yes. Every tool in this prototype is free to use."),
        ("Does SkinKita sell products?", "No. SkinKita is a guide. It helps you discover and compare products that local brands already sell."),
        ("Can the AI diagnose my skin?", "No. The AI gives general cosmetic observations only. See a dermatologist for any skin condition."),
        ("Is my selfie stored?", "No. A selfie is sent for analysis only if you give consent, and it is not saved by SkinKita."),
        ("Where does the product information come from?", f"From the SkinKita catalogue of {len(PRODUCTS)} entries. Always check the official packaging as well."),
    ]
    for q, ans in faqs:
        with st.expander(q):
            st.write(ans)
    render_html('<p class="sk-credit">Lifestyle photography: Unsplash (free licence). Photos are illustrative and '
                'do not show catalogue products.</p>')


def page_directory():
    page_header("Product directory", "Malaysian skincare directory",
                f"Search and filter all {len(PRODUCTS)} catalogue entries. Only information recorded in the catalogue is shown.")
    a, b = st.columns([3, 1])
    with a:
        bound(st.text_input, "Search", "dir_query", reset_page=True,
              placeholder="Search by product, brand, ingredient or skin type…")
    with b:
        bound(st.selectbox, "Sort by", "dir_sort",
              options=["Recommended order", "Product name A–Z", "Product name Z–A", "Brand A–Z", "Most ingredient detail first"])
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        bound(st.multiselect, "Brand", "dir_brands", reset_page=True, options=BRANDS, placeholder="All brands",
              format_func=lambda x: f"{x} ({BRAND_COUNTS[x]})")
    with c2:
        bound(st.multiselect, "Product type", "dir_types", reset_page=True,
              options=[t for t in PRODUCT_TYPES if TYPE_COUNTS.get(t)], placeholder="All types",
              format_func=lambda x: f"{x} ({TYPE_COUNTS[x]})",
              help="Grouped from the product name and catalogue category.")
    with c3:
        bound(st.selectbox, "Skin type guidance", "dir_skin", reset_page=True,
              options=["Any", "Oily", "Dry", "Combination", "Normal", "Sensitive", "Acne-prone", "Dehydrated"])
    with c4:
        bound(st.multiselect, "Skin concern", "dir_concerns", reset_page=True, options=CONCERNS,
              placeholder="Any concern", help="Matches concern keywords that appear in the catalogue text.")
    with st.expander("More filters", icon=":material/tune:"):
        m1, m2, m3 = st.columns([2, 2, 1.4])
        with m1:
            bound(st.text_input, "Ingredient contains", "dir_ingredient", reset_page=True, placeholder="e.g. niacinamide")
        with m2:
            bound(st.selectbox, "Ingredient information", "dir_info", reset_page=True,
                  options=["Any", "Has ingredient information", "Full ingredient list only"])
        with m3:
            st.write("")
            bound(st.checkbox, "Include “all skin types” products", "dir_all_types", reset_page=True,
                  help="When filtering by skin type, also show products whose guidance says they suit all skin types.")

    items = list(ENTRIES)
    q = normalize(ss["dir_query"])
    if q:
        items = [e for e in items if q in normalize(" ".join([e["product"], e["brand"], e["category"], e["ingredients"], e["skin_type"], e["ptype"]]))]
    if ss["dir_brands"]:
        items = [e for e in items if e["brand"] in ss["dir_brands"]]
    if ss["dir_types"]:
        items = [e for e in items if e["ptype"] in ss["dir_types"]]
    if ss["dir_skin"] != "Any":
        term = {"Acne-prone": "acne", "Dehydrated": "dehydrat"}.get(ss["dir_skin"], ss["dir_skin"].lower())
        items = [e for e in items if term in normalize(e["skin_type"])
                 or (ss["dir_all_types"] and "all skin types" in normalize(e["skin_type"]))]
    if ss["dir_concerns"]:
        items = [e for e in items if concern_matches(e, ss["dir_concerns"])]
    ing = normalize(ss["dir_ingredient"])
    if ing:
        items = [e for e in items if e["ingr"] != "none" and ing in normalize(e["ingredients"])]
    if ss["dir_info"] == "Has ingredient information":
        items = [e for e in items if e["ingr"] != "none"]
    elif ss["dir_info"] == "Full ingredient list only":
        items = [e for e in items if e["ingr"] == "full"]

    sort = ss["dir_sort"]
    if sort == "Product name A–Z":
        items.sort(key=lambda e: e["product"].lower())
    elif sort == "Product name Z–A":
        items.sort(key=lambda e: e["product"].lower(), reverse=True)
    elif sort == "Brand A–Z":
        items.sort(key=lambda e: (e["brand"].lower(), e["product"].lower()))
    elif sort == "Most ingredient detail first":
        rank = {"full": 0, "key": 1, "none": 2}
        items.sort(key=lambda e: (rank[e["ingr"]], e["brand"].lower()))

    active = sum([bool(ss["dir_query"]), bool(ss["dir_brands"]), bool(ss["dir_types"]), ss["dir_skin"] != "Any",
                  bool(ss["dir_concerns"]), bool(ss["dir_ingredient"]), ss["dir_info"] != "Any"])
    r1, r2 = st.columns([3, 1], vertical_alignment="center")
    r1.markdown(f"**{len(items)}** of {len(PRODUCTS)} products" + (f" · {active} filter{'s' if active > 1 else ''} active" if active else ""))
    if active:
        r2.button("Clear filters", icon=":material/close:", on_click=go_directory, key="dir_reset")

    if not items:
        empty_state("No products match these filters",
                    "Try removing a filter, checking the spelling, or searching for a broader ingredient name.")
        return

    per_page = ss["dir_per_page"]
    pages = max(1, (len(items) + per_page - 1) // per_page)
    ss["dir_page"] = min(max(1, ss["dir_page"]), pages)
    start = (ss["dir_page"] - 1) * per_page
    product_grid(items[start:start + per_page], "dir")

    if pages > 1:
        p1, p2, p3 = st.columns([1, 2, 1], vertical_alignment="center")
        p1.button("Previous", key="dir_prev", icon=":material/chevron_left:", disabled=ss["dir_page"] <= 1,
                  on_click=go, args=("Product Directory",), kwargs={"dir_page": ss["dir_page"] - 1})
        p2.markdown(f"<div style='text-align:center' class='jl-muted'>Page {ss['dir_page']} of {pages}</div>",
                    unsafe_allow_html=True)
        p3.button("Next", key="dir_next", icon=":material/chevron_right:", disabled=ss["dir_page"] >= pages,
                  on_click=go, args=("Product Directory",), kwargs={"dir_page": ss["dir_page"] + 1})


def page_ingredients():
    page_header("Ingredient explorer", "Understand what's inside",
                "Choose an ingredient to see its general cosmetic role and which SkinKita catalogue products mention it.")
    counts = ingredient_counts()
    notice(f"<b>Coverage:</b> {WITH_INGREDIENTS} of {len(PRODUCTS)} catalogue entries include ingredient information. "
           "Products without ingredient data cannot appear in these results.")
    a, b = st.columns([1, 1])
    with a:
        bound(st.selectbox, "Choose an ingredient", "ing_selected", options=list(INGREDIENT_LIBRARY.keys()),
              format_func=lambda x: f"{x} — {counts[x]} products")
    with b:
        bound(st.text_input, "Or type another ingredient", "ing_custom", placeholder="e.g. bakuchiol, peptide, rice")
    custom = (ss.get("ing_custom") or "").strip()
    if custom:
        term_label = custom
        terms = [normalize(custom)]
    else:
        term_label = ss.get("ing_selected") or "Niacinamide"
        terms = INGREDIENT_LIBRARY.get(term_label, [normalize(term_label)])
    matches = [e for e in ENTRIES if mentions_ingredient(e, terms)]
    funcs = infer_ingredient_function(term_label)

    left, right = st.columns([1, 2], gap="large")
    with left:
        with st.container(border=True):
            render_html(f'{icon("flask")}<h3 style="margin:.6rem 0 .2rem 0">{esc(term_label)}</h3>'
                        f'<div class="jl-tile" style="border:none;padding:0"><div class="count">{len(matches)} catalogue products</div></div>')
            if funcs:
                for f in funcs:
                    st.write(f)
            else:
                st.caption("No general function note is available for this ingredient in SkinKita. Check the exact INCI name "
                           "and reliable ingredient references.")
            if matches:
                brand_split = pd.Series([m["brand"] for m in matches]).value_counts()
                st.markdown("**Brands using it**")
                render_html(chips([f"{b} · {n}" for b, n in brand_split.items()], "neutral"))
        st.caption("General education only — results depend on concentration and the full formula.")
    with right:
        if matches:
            product_grid(matches[:24], "ing", cols=2)
            if len(matches) > 24:
                st.caption(f"Showing 24 of {len(matches)} products.")
                st.button("See all in the directory", key="ing_all", on_click=go_directory,
                          kwargs={"dir_ingredient": terms[0]})
        else:
            empty_state("No catalogue products mention this ingredient",
                        "Try another spelling or a shorter name (for example “hyaluron” instead of “hyaluronic acid”).",
                        "flask")


SKIN_ANSWERS = {
    "Oily all over": "Oily",
    "Oily T-zone, normal/dry cheeks": "Combination",
    "Tight or flaky": "Dry",
    "Comfortable, not too oily or dry": "Normal",
    "Not sure": "Not sure",
}


def page_analysis():
    page_header("AI Skin Analysis", "Your personal skin profile",
                "Combine an optional selfie review with a short questionnaire for cautious, catalogue-based product matching.")
    notice("<b>Cosmetic education, not a medical device.</b> Photo observations are not diagnoses and cannot reliably "
           "determine skin type, hydration, oil production or skin-barrier health. For persistent, painful or worsening "
           "symptoms, please see a qualified dermatologist.")
    has_ai = ai_available()

    st.markdown("### 1 · Add a selfie *(optional)*")
    g, u = st.columns([1, 1.3], gap="large")
    with g:
        render_html("""
        <div class="jl-tile">
          <b>For the most useful observations</b>
          <p style="margin-top:.5rem">• Face a window for soft, even daylight<br>• Remove makeup and turn off beauty filters<br>
          • Hold the camera at eye level, face centred<br>• Keep the image in focus, under 8 MB</p>
          <p style="margin-top:.6rem">Only upload your own photo, or one you have permission to use.</p>
        </div>""")
    with u:
        if not has_ai:
            st.info("Photo review is currently unavailable because the AI service isn't configured on this site. "
                    "You can still complete the questionnaire below for product matches.", icon=":material/info:")
        photo = st.file_uploader("Upload a selfie (JPG, JPEG, PNG or WEBP)", type=["jpg", "jpeg", "png", "webp"],
                                 key="skin_photo", disabled=not has_ai)
        if photo is not None and len(photo.getvalue()) > 8 * 1024 * 1024:
            st.error("This image is larger than 8 MB. Please upload a smaller photo.")
            photo = None
        if photo is not None:
            st.image(photo, caption="Preview", width=220)
        photo_consent = st.checkbox(
            "I consent to sending this photo to the OpenAI API for visual analysis. SkinKita resizes it in memory and does not save it.",
            value=False, disabled=not has_ai or photo is None)

    st.markdown("### 2 · Tell us about your skin")
    st.caption("Answer based on how your skin usually behaves, not just how it feels today.")
    with st.form("skin_quiz"):
        q1, q2 = st.columns(2, gap="large")
        with q1:
            skin = st.radio("How does your skin usually feel by midday?", list(SKIN_ANSWERS.keys()))
            sensitivity = st.radio("How does your skin react to new products?",
                                   ["Very sensitive", "Somewhat sensitive", "Usually tolerates products", "Not sure"])
        with q2:
            concerns = st.multiselect("What are your main skin concerns? (up to 3)", CONCERNS, max_selections=3)
            breakouts = st.selectbox("How often do you experience breakouts?", ["Frequently", "Sometimes", "Rarely", "Never"])
            budget = st.select_slider("Preferred budget per product (RM)",
                                      options=["Below RM30", "RM30–RM60", "RM60–RM100", "RM100+"],
                                      help="Prices are not included in the catalogue yet, so budget is saved to your profile but not used for filtering.")
            avoid = st.text_input("Ingredients you want to avoid (optional)", placeholder="e.g. fragrance, alcohol — separate with commas")
        submitted = st.form_submit_button("Analyse my skin & get recommendations", type="primary", icon=":material/auto_awesome:")

    if submitted:
        skin_type = SKIN_ANSWERS.get(skin, "Not sure")
        ss["skin_result"] = {"skin_type": skin_type, "concerns": concerns, "sensitivity": sensitivity,
                             "breakouts": breakouts, "budget": budget, "avoid": avoid}
        ss.pop("skin_photo_analysis", None)
        ss.pop("skin_photo_error_detail", None)
        if photo is not None and photo_consent:
            if not get_openai_api_key():
                ss["skin_photo_error"] = "No OpenAI API key is configured, so the photo was not analysed. Your questionnaire results are shown below."
            else:
                try:
                    with st.spinner("Reviewing visible features in your photo…"):
                        ss["skin_photo_analysis"] = analyze_skin_photo(photo)
                    ss.pop("skin_photo_error", None)
                except Exception as exc:
                    ss["skin_photo_error"] = friendly_ai_error(exc) + " Your questionnaire results are still shown below."
                    ss["skin_photo_error_detail"] = f"{type(exc).__name__}: {exc}"
        elif photo is not None and not photo_consent:
            ss["skin_photo_error"] = "Photo analysis was skipped because consent was not given. Your questionnaire results are shown below."
        else:
            ss.pop("skin_photo_error", None)

    result = ss.get("skin_result")
    if not result:
        st.write("")
        empty_state("Your results will appear here",
                    "Complete the questionnaire above and select “Analyse my skin”.", "face")
        return

    st.divider()
    st.markdown("## Your results")
    render_html(f"""
    <div class="jl-kv">
      <div><div class="k">Likely skin type</div><div class="v">{esc(result['skin_type'])}</div></div>
      <div><div class="k">Sensitivity</div><div class="v">{esc(result['sensitivity'])}</div></div>
      <div><div class="k">Breakouts</div><div class="v">{esc(result['breakouts'])}</div></div>
      <div><div class="k">Budget</div><div class="v">{esc(result['budget'])}</div></div>
    </div>""")
    render_html("<b>Main concerns:</b> " + (chips(result["concerns"]) if result["concerns"] else '<span class="jl-muted">Not specified</span>'))
    if result.get("avoid"):
        render_html("<b>Avoiding:</b> " + chips(split_avoid_terms(result["avoid"]), "neutral"))
    st.caption("Skin type is estimated from your questionnaire answer only.")

    photo_report = ss.get("skin_photo_analysis")
    photo_error = ss.get("skin_photo_error")
    st.markdown("### AI photo observations")
    if photo_report:
        with st.container(border=True):
            st.markdown(photo_report)
        st.caption("AI-generated cosmetic observations only. Lighting, camera processing, makeup and image quality can affect results.")
    elif photo_error:
        st.info(photo_error, icon=":material/info:")
        if ss.get("skin_photo_error_detail"):
            with st.expander("Technical details"):
                st.code(ss["skin_photo_error_detail"])
    else:
        st.caption("No selfie was analysed — results below are based on your questionnaire only.")

    st.markdown("### Recommended products")
    st.caption("Matched on wording in the SkinKita catalogue. These are suggestions to explore, not a guarantee of compatibility.")
    ranked = rank_recommendations(result)
    if not ranked:
        empty_state("No confident catalogue match",
                    "Try selecting different concerns or removing ingredients from your avoid list.", "search")
    else:
        types_present = [t for t in PRODUCT_TYPES if any(entry_for(p)["ptype"] == t for _, p, _ in ranked[:40])]
        f1, _ = st.columns([1, 2])
        with f1:
            bound(st.selectbox, "Show", "rec_type", options=["All product types"] + types_present)
        chosen = ss.get("rec_type", "All product types")
        shown = [(s, p, m) for s, p, m in ranked if chosen == "All product types" or entry_for(p)["ptype"] == chosen][:12]
        reasons, matched_map, items = {}, {}, []
        for _, p, m in shown:
            e = entry_for(p)
            items.append(e)
            matched_map[e["id"]] = m
            if result["skin_type"] != "Not sure" and result["skin_type"].lower() in normalize(p["skin_type"]):
                reasons[e["id"]] = [f"Mentions {result['skin_type'].lower()} skin"]
        product_grid(items, "rec", matched_map=matched_map, reasons_map=reasons)
    st.caption("Budget is recorded, but prices are not in the source catalogue, so price filtering is not applied.")
    n1, n2, _ = st.columns([1, 1, 1])
    n1.button("Build my AM/PM routine", type="primary", icon=":material/routine:", on_click=go,
              args=("Skincare Routine",), key="an_routine")
    n2.button("Ask the AI Assistant", icon=":material/forum:", on_click=go, args=("SkinKita AI Assistant",), key="an_chat")
    notice("<b>Patch test new products</b> and introduce one at a time. This questionnaire is not a medical diagnosis.")


def page_routine():
    page_header("Personalised routine", "Your AM & PM routine",
                "A simple morning and evening routine built only from products in the SkinKita Malaysian catalogue.")
    analysis_profile = ss.get("skin_result")
    source_opts = (["Use my AI Skin Analysis profile", "Create a custom profile"] if analysis_profile
                   else ["Create a custom profile"])
    if analysis_profile:
        bound(st.radio, "Profile", "routine_source", options=source_opts, horizontal=True, label_visibility="collapsed")
    source = ss.get("routine_source", source_opts[0]) if analysis_profile else source_opts[0]

    profile = None
    if source == "Use my AI Skin Analysis profile" and analysis_profile:
        profile = analysis_profile
        render_html(f'<div class="jl-notice"><b>Profile:</b> {esc(profile.get("skin_type", "Not sure"))} skin · '
                    f'{esc(profile.get("sensitivity", "Not sure"))}'
                    + (" · " + chips(profile.get("concerns", [])) if profile.get("concerns") else "") + "</div>")
    else:
        if not analysis_profile:
            st.caption("Tip: complete the AI Skin Analysis to build a routine from your full questionnaire.")
        saved = ss.get("routine_profile") or {}
        with st.form("routine_profile_form"):
            f1, f2 = st.columns(2)
            skin_opts = ["Not sure", "Oily", "Combination", "Dry", "Normal"]
            sens_opts = ["Not sure", "Very sensitive", "Somewhat sensitive", "Usually tolerates products"]
            routine_skin = f1.selectbox("Skin type / usual skin feel", skin_opts,
                                        index=skin_opts.index(saved.get("skin_type", "Not sure")))
            routine_sensitivity = f2.selectbox("Sensitivity", sens_opts,
                                               index=sens_opts.index(saved.get("sensitivity", "Not sure")))
            routine_concerns = f1.multiselect("Main concerns", CONCERNS, default=saved.get("concerns", []))
            routine_avoid = f2.text_input("Ingredients to avoid (comma-separated)", value=saved.get("avoid", ""))
            routine_submit = st.form_submit_button("Build my routine", type="primary", icon=":material/auto_awesome:")
        if routine_submit:
            ss["routine_profile"] = {
                "skin_type": routine_skin, "concerns": routine_concerns,
                "sensitivity": routine_sensitivity, "avoid": routine_avoid,
                "budget": "Not specified", "breakouts": "Not specified",
            }
        profile = ss.get("routine_profile")

    if not profile:
        empty_state("Your routine will appear here", "Fill in the profile above and select “Build my routine”.", "routine")
        return

    candidates = routine_candidates(profile)
    am_steps = ["Cleanser", "Toner / essence", "Serum / treatment", "Moisturiser", "Sunscreen"]
    pm_steps = ["Cleanser", "Toner / essence", "Serum / treatment", "Moisturiser"]
    am_col, pm_col = st.columns(2, gap="large")
    for col, title, steps, tag in ((am_col, "Morning", am_steps, "am"), (pm_col, "Evening", pm_steps, "pm")):
        with col:
            render_html(f'<div class="jl-eyebrow" style="margin-top:1rem">{"AM" if tag == "am" else "PM"} routine</div>'
                        f'<h2 style="margin:0">{title}</h2>')
            for idx, role in enumerate(steps, 1):
                opt = '<span class="opt">Optional</span>' if role == "Toner / essence" else ""
                render_html(f'<div class="jl-step-label"><div class="n">{idx}</div><b>{esc(role)}</b>{opt}</div>')
                options = candidates.get(role, [])
                if not options:
                    st.info(f"No suitable {role.lower()} could be identified from the catalogue data. "
                            "Do not substitute an unverified product.", icon=":material/info:")
                    continue
                score, product, matched = options[0]
                reasons = [] if score > 0 else ["Closest catalogue match"]
                product_card(product, f"rt_{tag}_{idx}", matched=matched, reasons=reasons, show_text=False)
                alts = options[1:3]
                if alts:
                    with st.expander("Alternatives"):
                        for _, ap, am in alts:
                            ae = entry_for(ap)
                            st.markdown(f"**{ae['product']}** · {ae['brand']}" + (f"  \n*{', '.join(am)}*" if am else ""))
    st.write("")
    notice("<b>Introduce products gradually.</b> Avoid starting several exfoliating or strong active products at the same "
           "time, especially if your skin is sensitive. Routine suggestions are catalogue-based and are not medical "
           "prescriptions; SkinKita does not infer missing ingredients or guarantee products layer well together.")


def _ingredient_set(raw):
    parts = re.split(r",(?![^()]*\))", str(raw))
    return {re.sub(r"^[\s.;:]+|[\s.;:]+$", "", x).lower() for x in parts if x.strip(" .;:")}


def page_compare():
    page_header("Product comparison", "Compare side by side",
                "Compare 2–4 products using information recorded in the SkinKita catalogue.")
    labels = {e["id"]: f"{e['product']} — {e['brand']}" for e in ENTRIES}
    ss["compare_ids"] = [i for i in ss.get("compare_ids", []) if i in labels]
    ss["w_compare"] = list(ss["compare_ids"])

    def _sync_compare():
        ss["compare_ids"] = list(ss["w_compare"])

    st.multiselect("Select products to compare", list(labels.keys()), format_func=lambda i: labels[i],
                   max_selections=4, key="w_compare", on_change=_sync_compare,
                   placeholder="Search for a product…",
                   help="Tip: use the Compare button on any product card in the directory.")
    selected = [ENTRIES[i] for i in ss["compare_ids"]]
    if len(selected) < 2:
        empty_state("Select at least two products",
                    "Choose products above, or tap “Compare” on product cards in the directory.", "scale")
        st.write("")
        c = st.columns([1, 1, 2])
        c[0].button("Go to directory", icon=":material/storefront:", on_click=go, args=("Product Directory",), key="cmp_dir")
        return

    cols = st.columns(len(selected))
    for col, e in zip(cols, selected):
        with col:
            with st.container(border=True):
                render_html(f"""
                {product_visual(e, "small")}
                <div class="jl-pcard-brand" style="margin-top:.6rem">{esc(e['brand'])}</div>
                <div class="jl-pcard-name">{esc(e['product'])}</div>""")
                st.button("Remove", key=f"cmp_rm_{e['id']}", on_click=toggle_compare, args=(e["id"],), icon=":material/close:")

    def cell(text):
        return esc(text if text else "Not provided")

    rows = [
        ("Product type", [e["ptype"] for e in selected]),
        ("Catalogue category", [e["category"] for e in selected]),
        ("Ingredient information", [INGREDIENT_STATUS_LABEL[e["ingr"]] for e in selected]),
        ("Skin-type guidance", [e["skin_type"] for e in selected]),
        ("Concern keywords", [", ".join(concern_matches(e, CONCERNS)) or "None found" for e in selected]),
        ("Recognised ingredients", [", ".join(k.title() for k, _ in recognised_ingredients(e["ingredients"])) if e["ingr"] != "none" else "Not provided" for e in selected]),
    ]
    head = "<tr><th></th>" + "".join(f"<th>{esc(e['product'])}</th>" for e in selected) + "</tr>"
    body = "".join("<tr><td class='lab'>" + esc(lab) + "</td>" + "".join(f"<td>{cell(v)}</td>" for v in vals) + "</tr>"
                   for lab, vals in rows)
    st.write("")
    render_html(f'<div class="jl-scroll"><table class="jl-table">{head}{body}</table></div>')

    st.markdown("### Ingredient overlap")
    sets = [(_ingredient_set(e["ingredients"]) if e["ingr"] == "full" else None) for e in selected]
    if any(s is None for s in sets):
        missing = [e["product"] for e, s in zip(selected, sets) if s is None]
        st.info("Ingredient overlap needs a full ingredient list for every product. Not available for: "
                + ", ".join(missing) + ".", icon=":material/info:")
    else:
        common = set.intersection(*sets)
        if common:
            st.markdown("**Listed in every selected product:**")
            render_html(chips(sorted(common), "neutral"))
        else:
            st.write("No identical ingredient names were found across every selected product.")
    for e, s in zip(selected, sets):
        with st.expander(f"Full catalogue ingredients — {e['product']}"):
            st.write(e["ingredients"] if e["ingr"] != "none" else "Not provided in the catalogue.")
            if s is not None and all(x is not None for x in sets):
                unique = s - set.intersection(*sets)
                st.caption("Not shared by every selected product: " + (", ".join(sorted(unique)) if unique else "None identified"))
    st.caption("This comparison reports catalogue data only. It does not rank efficacy or decide which product is best.")


def page_progress():
    page_header("Skin progress tracker", "Track how your skin changes",
                "Record your own observations over time. Scores are personal notes, not clinical measurements.")
    init_progress_db()
    form_col, sum_col = st.columns([1.35, 1], gap="large")
    with form_col:
        with st.form("progress_entry_form", clear_on_submit=True):
            st.markdown("#### New entry")
            record_date = st.date_input("Date", value=datetime.now().date())
            st.caption("0 = not noticeable · 5 = very noticeable")
            cols = st.columns(3)
            ratings = {}
            for i, metric in enumerate(PROGRESS_METRICS):
                with cols[i % 3]:
                    ratings[metric] = st.slider(metric, 0, 5, 0, key=f"progress_{metric}")
            routine_notes = st.text_input("Products or routine used (optional)")
            general_notes = st.text_area("Notes, reactions or changes (optional)", height=90)
            progress_photo = st.file_uploader("Optional progress photo (JPG/PNG, max 5 MB)", type=["jpg", "jpeg", "png"], key="progress_photo")
            save_entry = st.form_submit_button("Save entry", type="primary", icon=":material/save:")
        if save_entry:
            photo_bytes = progress_photo.getvalue() if progress_photo else None
            if photo_bytes and len(photo_bytes) > 5 * 1024 * 1024:
                st.error("This photo is larger than 5 MB. Please upload a smaller image.")
            else:
                save_progress_record(record_date, ratings, routine_notes, general_notes, photo_bytes)
                ss["_flash"] = "Entry saved for this browser session."
                st.rerun()

    records = load_progress_records()
    with sum_col:
        st.markdown("#### Summary")
        if records.empty:
            empty_state("No entries yet", "Add your first entry to start seeing trends.", "chart")
        else:
            ordered = records.sort_values("record_date")
            latest = ordered.iloc[-1]
            render_html(f"""
            <div class="jl-kv" style="grid-template-columns:1fr 1fr">
              <div><div class="k">Entries</div><div class="v">{len(records)}</div></div>
              <div><div class="k">Latest</div><div class="v">{esc(latest['record_date'])}</div></div>
            </div>""")
            if len(ordered) >= 2:
                first = ordered.iloc[0]
                st.caption(f"Change since first entry ({first['record_date']})")
                mc = st.columns(3)
                for i, (label, col) in enumerate(zip(PROGRESS_METRICS, PROGRESS_COLUMNS)):
                    delta = int(latest[col]) - int(first[col])
                    mc[i % 3].metric(label, int(latest[col]), delta=delta, delta_color="inverse")
            else:
                st.caption("Add another entry to see changes over time.")
        notice("<b>Privacy:</b> entries and photos stay in this browser session only — they are not saved to an account "
               "or shared database and may be lost when the session ends.")

    if records.empty:
        return
    st.divider()
    t1, t2, t3 = st.tabs(["Trends", "History", "Photos"])
    with t1:
        chart_data = records.copy()
        chart_data["record_date"] = pd.to_datetime(chart_data["record_date"])
        chart_data = chart_data.sort_values("record_date").set_index("record_date")[PROGRESS_COLUMNS]
        chart_data.columns = PROGRESS_METRICS
        st.line_chart(chart_data)
        st.caption("Charts show only the scores you entered. A change is not a medical conclusion.")
    with t2:
        table = records.rename(columns={"record_date": "Date", "routine_notes": "Routine", "general_notes": "Notes",
                                        **dict(zip(PROGRESS_COLUMNS, PROGRESS_METRICS))})
        st.dataframe(table, hide_index=True)
    with t3:
        photos = [r for r in ss["skinkita_progress_records"] if r.get("photo")]
        if photos:
            pc = st.columns(4)
            for i, r in enumerate(sorted(photos, key=lambda r: r["record_date"])):
                pc[i % 4].image(r["photo"], caption=r["record_date"])
        else:
            st.caption("No progress photos added yet.")
    with st.expander("Clear progress records"):
        st.warning("This permanently clears all records held in your current browser session.")
        confirm = st.checkbox("I understand", key="progress_clear_confirm")
        if st.button("Delete all records", disabled=not confirm, icon=":material/delete:"):
            ss["skinkita_progress_records"] = []
            ss["_flash"] = "Progress records cleared."
            st.rerun()


SUGGESTED_QUESTIONS = [
    "Which sunscreens in the catalogue mention sensitive skin?",
    "What does niacinamide do, and which products contain it?",
    "Suggest a simple routine for oily, acne-prone skin.",
    "Which products list ceramides for dry skin?",
    "Can I use salicylic acid and retinol together?",
    "Compare two hydrating toners from the catalogue.",
]


def page_assistant():
    page_header("SkinKita AI Assistant", "Ask SkinKita",
                "Questions about ingredients, catalogue products or organising a simple routine — answered from the SkinKita catalogue.")
    ss.setdefault("skinkita_chat", [])
    has_key = bool(get_openai_api_key())
    has_pkg = openai_package_available()

    if not has_key or not has_pkg:
        reason = ("the OpenAI Python package is not installed" if has_key and not has_pkg
                  else "no OpenAI API key is configured")
        render_html(f"""
        <div class="jl-band">
          <div class="jl-eyebrow">Assistant offline</div>
          <h2>The AI Assistant isn't available right now.</h2>
          <p class="jl-muted">It can't answer because {esc(reason)}. Site owners: add <code>OPENAI_API_KEY</code>
          under <b>App settings → Secrets</b> in Streamlit Community Cloud, then reboot the app.
          In the meantime, every other SkinKita tool works without AI.</p>
        </div>""")
        st.write("")
        c = st.columns([1, 1, 2])
        c[0].button("Browse products", icon=":material/storefront:", on_click=go, args=("Product Directory",), key="as_dir")
        c[1].button("Explore ingredients", icon=":material/science:", on_click=go, args=("Ingredient Explorer",), key="as_ing")
        st.chat_input("The assistant is offline", disabled=True)
        return

    notice("<b>Educational only.</b> Product-specific answers come from the SkinKita catalogue. The assistant cannot diagnose skin conditions."
           + (" Your AI Skin Analysis profile is shared with the assistant to personalise answers." if ss.get("skin_result") else ""))

    if not ss["skinkita_chat"]:
        st.markdown("##### Try asking")
        qc = st.columns(2)
        for i, q in enumerate(SUGGESTED_QUESTIONS):
            qc[i % 2].button(q, key=f"sugg_{i}", on_click=lambda q=q: ss.__setitem__("pending_question", q))

    for message in ss["skinkita_chat"]:
        with st.chat_message(message["role"], avatar=":material/person:" if message["role"] == "user" else ":material/spa:"):
            if message.get("error"):
                st.error(message["content"])
            else:
                st.markdown(message["content"])

    typed = st.chat_input("Ask SkinKita about skincare…")
    question = typed or ss.pop("pending_question", None)
    if question:
        history = [m for m in ss["skinkita_chat"] if not m.get("error")]
        ss["skinkita_chat"].append({"role": "user", "content": question})
        with st.chat_message("user", avatar=":material/person:"):
            st.markdown(question)
        with st.chat_message("assistant", avatar=":material/spa:"):
            try:
                with st.spinner("Checking the SkinKita catalogue…"):
                    answer = safe_chat_answer(question, ss.get("skin_result"), history=history)
                st.markdown(answer)
                ss["skinkita_chat"].append({"role": "assistant", "content": answer})
            except Exception as exc:
                msg = friendly_ai_error(exc)
                st.error(msg)
                with st.expander("Technical details"):
                    st.code(f"{type(exc).__name__}: {exc}")
                ss["skinkita_chat"].append({"role": "assistant", "content": msg, "error": True})

    if ss["skinkita_chat"]:
        c = st.columns([1, 3])
        if c[0].button("Clear conversation", icon=":material/delete_sweep:", key="chat_clear"):
            ss["skinkita_chat"] = []
            st.rerun()


def page_sunscreen():
    page_header("Sun care", "Sunscreen reapplication reminder",
                "Set a live countdown that reminds you to reapply sunscreen while you're outdoors.")
    reminder = ss.get("sun_reminder")
    left, right = st.columns([1, 1.2], gap="large")
    with left:
        with st.container(border=True):
            st.markdown("#### Reminder settings")
            interval = st.select_slider("Remind me every", options=[60, 90, 120, 150, 180],
                                        value=(reminder or {}).get("mins", 120), format_func=lambda x: f"{x} minutes")
            label = st.text_input("Reminder message", value=(reminder or {}).get("label", "Time to reapply sunscreen!"))
            b1, b2 = st.columns(2)
            if not reminder:
                if b1.button("Start reminder", type="primary", icon=":material/play_arrow:"):
                    ss["sun_reminder"] = {"start_ms": int(time_module.time() * 1000), "mins": int(interval), "label": label}
                    st.rerun()
            else:
                if b1.button("I've just reapplied", type="primary", icon=":material/restart_alt:"):
                    ss["sun_reminder"] = {"start_ms": int(time_module.time() * 1000), "mins": int(interval), "label": label}
                    st.rerun()
                if b2.button("Stop reminder", icon=":material/stop:"):
                    ss.pop("sun_reminder", None)
                    st.rerun()
                if reminder.get("mins") != interval or reminder.get("label") != label:
                    st.caption("Select “I've just reapplied” to apply your new settings.")
    with right:
        reminder = ss.get("sun_reminder")
        if not reminder:
            empty_state("No reminder running", "Choose an interval and select “Start reminder”.", "sun")
        else:
            components.html(f"""
            <div style="font-family:Manrope,system-ui,sans-serif;background:#fff;border:1px solid #E5D7C5;border-radius:18px;padding:22px 24px;color:#3A2A20">
              <div style="letter-spacing:.18em;text-transform:uppercase;font-size:11px;font-weight:700;color:#8A5A3B">Next reapplication in</div>
              <div id="cd" style="font-family:Georgia,serif;font-size:52px;font-weight:600;margin:6px 0 4px 0">--:--</div>
              <div style="height:6px;background:#EFE2D1;border-radius:6px;overflow:hidden"><div id="bar" style="height:6px;width:0;background:#8A5A3B"></div></div>
              <div id="status" style="font-size:13px;color:#7A6858;margin-top:12px">Every {int(reminder['mins'])} minutes while this tab stays open.</div>
              <div id="due" style="display:none;margin-top:12px;background:#EFE2D1;color:#7A4A2C;border-radius:12px;padding:10px 12px;font-weight:600"></div>
              <button id="notif" style="margin-top:14px;border:1px solid #E5D7C5;background:#fff;border-radius:999px;padding:8px 16px;font-weight:600;color:#3A2A20;cursor:pointer">Enable desktop notifications</button>
            </div>
            <script>
            const start={int(reminder['start_ms'])}, period={int(reminder['mins'])}*60000, msg={json.dumps(reminder['label'])};
            let lastCycle=Math.floor((Date.now()-start)/period);
            const cd=document.getElementById('cd'), bar=document.getElementById('bar'), due=document.getElementById('due');
            const nb=document.getElementById('notif'), status=document.getElementById('status');
            function chime(){{ try{{ const c=new (window.AudioContext||window.webkitAudioContext)(); const o=c.createOscillator(); const g=c.createGain();
              o.frequency.value=660; o.connect(g); g.connect(c.destination); g.gain.setValueAtTime(.12,c.currentTime);
              g.gain.exponentialRampToValueAtTime(.0001,c.currentTime+1.2); o.start(); o.stop(c.currentTime+1.2);}}catch(e){{}} }}
            function remind(){{
              due.style.display='block'; due.textContent='☀ '+msg;
              chime();
              try{{ if('Notification' in window && Notification.permission==='granted') new Notification('SkinKita',{{body:msg}}); }}catch(e){{}}
            }}
            function tick(){{
              const now=Date.now(), elapsed=now-start, cycle=Math.floor(elapsed/period);
              if(cycle>lastCycle){{ lastCycle=cycle; remind(); }}
              const rem=period-(elapsed%period), m=Math.floor(rem/60000), s=Math.floor((rem%60000)/1000);
              cd.textContent=String(m).padStart(2,'0')+':'+String(s).padStart(2,'0');
              bar.style.width=(100*(elapsed%period)/period).toFixed(1)+'%';
            }}
            tick(); setInterval(tick,1000);
            if(!('Notification' in window)){{ nb.style.display='none'; }}
            else if(Notification.permission==='granted'){{ nb.textContent='Desktop notifications on'; nb.disabled=true; }}
            nb.onclick=()=>{{ try{{ Notification.requestPermission().then(p=>{{
                if(p==='granted'){{ nb.textContent='Desktop notifications on'; nb.disabled=true; }}
                else {{ status.textContent='Notifications were not allowed — the on-screen reminder and chime will still appear.'; }}
              }}); }}catch(e){{ status.textContent='This browser blocked notifications here — the on-screen reminder will still appear.'; }} }};
            </script>""", height=250)
            st.caption("Reminders work only while this page stays open. Some browsers block notifications inside embedded apps — "
                       "the on-screen reminder and chime will still appear.")

    section_header("Sunscreen basics")
    tips = [("sun", "Apply enough", "Apply sunscreen generously and evenly to all exposed skin."),
            ("routine", "Every ~2 hours", "Reapply approximately every 2 hours when outdoors."),
            ("drop", "After water or sweat", "Reapply after swimming, heavy sweating or towel-drying."),
            ("leaf", "Layer protection", "Use shade, clothing and a hat as additional sun protection.")]
    render_html('<div class="jl-grid">' + "".join(
        f'<div class="jl-tile">{icon(i)}<h4>{esc(t)}</h4><p>{esc(d)}</p></div>' for i, t, d in tips) + "</div>")
    st.caption("General guidance — always follow the product label.")

    section_header("Sunscreens in the SkinKita catalogue",
                   f"{TYPE_COUNTS['Sunscreen']} SPF products identified from product names and categories.")
    suns = [e for e in ENTRIES if e["ptype"] == "Sunscreen"]
    product_grid(suns[:6], "sun")
    st.button("View all sunscreens", key="sun_all", on_click=go_directory, kwargs={"dir_types": ["Sunscreen"]},
              icon=":material/arrow_forward:")


# ===========================================================================
# ROUTER
# ===========================================================================
ROUTES = {
    "Home": page_home,
    "Product Directory": page_directory,
    "Ingredient Explorer": page_ingredients,
    "AI Skin Analysis": page_analysis,
    "Skincare Routine": page_routine,
    "Product Comparison": page_compare,
    "Skin Progress Tracker": page_progress,
    "SkinKita AI Assistant": page_assistant,
    "Sunscreen Reminder": page_sunscreen,
}
ROUTES.get(page, page_home)()
footer()
