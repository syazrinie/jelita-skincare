# JELITA — Malaysian local skincare discovery website
# Run: pip install streamlit pandas
#      streamlit run jelita_website.py

import base64
import io
import json
import os
import re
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

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');
:root{--rose:#c77f94;--rose-dark:#98566c;--blush:#f7e8ec;--ivory:#fffaf7;--ink:#45343a;--muted:#82747a;--line:#efe3e4;--sage:#e9eee8;}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;color:var(--ink)}
.stApp{background:linear-gradient(180deg,#fffaf7 0%,#fff 42%,#fffaf7 100%)}
.block-container{max-width:1440px;padding-top:2rem;padding-bottom:4rem}
h1,h2,h3{font-family:'Playfair Display',serif!important;color:var(--ink)!important;letter-spacing:-.025em}
h1{font-size:2.65rem!important;line-height:1.12!important}h2{font-size:1.85rem!important}h3{font-size:1.25rem!important}
p,li,.stMarkdown{color:#5e5055}
[data-testid="stSidebar"]{background:#f8eef0;border-right:1px solid #efdee2}
[data-testid="stSidebar"] [data-testid="stMarkdown"] h2{font-family:'Playfair Display',serif!important;font-size:2rem!important;color:#8f5368!important}
[data-testid="stSidebar"] .stRadio label{font-weight:600;color:#624b54}
[data-testid="stSidebar"] [role="radiogroup"]{gap:.28rem}
[data-testid="stSidebar"] [role="radiogroup"] label{padding:.45rem .6rem;border-radius:12px}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:#f1dfe4}
.hero{position:relative;overflow:hidden;padding:3.2rem 3.2rem 3rem;border-radius:30px;background:radial-gradient(circle at 88% 18%,rgba(255,255,255,.8),transparent 25%),linear-gradient(115deg,#f5e2e7 0%,#fbf0ed 52%,#f5eee7 100%);border:1px solid #f0dfe3;margin-bottom:1.5rem;box-shadow:0 18px 45px rgba(137,83,101,.08)}
.hero:after{content:'J';position:absolute;right:5%;top:-55px;font-family:'Playfair Display',serif;font-size:23rem;line-height:1;color:rgba(177,112,133,.08);pointer-events:none}
.eyebrow{letter-spacing:.19em;text-transform:uppercase;font-size:.72rem;color:#995c70;font-weight:700}
.hero h1{font-family:'Playfair Display',serif!important;font-size:clamp(2.8rem,5vw,4.5rem)!important;line-height:1.02!important;color:#573b46!important;margin:.8rem 0 1rem;max-width:760px}
.hero p{font-size:1.05rem;line-height:1.75;color:#6b555e;max-width:660px}
.hero-note{display:inline-block;margin-top:1rem;padding:.55rem .9rem;border:1px solid rgba(160,100,120,.22);border-radius:999px;background:rgba(255,255,255,.55);color:#87566a;font-size:.82rem;font-weight:600}
.section-kicker{font-size:.72rem;letter-spacing:.16em;text-transform:uppercase;color:#a16b7c;font-weight:700;margin-bottom:.25rem}
.feature-card{height:100%;padding:1.2rem 1.25rem;border:1px solid var(--line);border-radius:20px;background:#fff;box-shadow:0 8px 24px rgba(87,59,70,.045)}
.feature-icon{width:42px;height:42px;border-radius:14px;background:#f8e9ed;display:flex;align-items:center;justify-content:center;font-size:1.25rem;margin-bottom:.8rem}
.feature-card h3{font-family:'Playfair Display',serif;font-size:1.2rem;color:#563c46;margin:.2rem 0 .45rem}
.feature-card p{font-size:.9rem;line-height:1.6;color:#7a6870;margin:0}
.brand-chip{display:inline-block;padding:.48rem .8rem;margin:.2rem;border-radius:999px;background:#f8edf0;border:1px solid #f0dfe4;color:#815367;font-size:.82rem;font-weight:600}
.pill{display:inline-block;background:#f8e9ed;color:#87566a;padding:5px 10px;border-radius:999px;font-size:.76rem;margin:2px}
.small-muted{color:var(--muted);font-size:.84rem}
div[data-testid="stMetric"]{background:#fff;border:1px solid var(--line);padding:16px 18px;border-radius:18px;box-shadow:0 6px 18px rgba(87,59,70,.04)}
div[data-testid="stMetric"] label{color:#90717d!important;font-weight:600}
div[data-testid="stMetric"] [data-testid="stMetricValue"]{color:#694657!important;font-family:'Playfair Display',serif}
.stButton>button,.stFormSubmitButton>button{border-radius:999px;border:1px solid #d9a6b5;background:#bd7e93;color:white;font-weight:700;padding:.55rem 1.15rem;transition:all .2s ease}
.stButton>button:hover,.stFormSubmitButton>button:hover{background:#a9687e;border-color:#a9687e;color:white;transform:translateY(-1px)}
.stTextInput input,.stTextArea textarea,.stSelectbox div[data-baseweb="select"]>div,.stMultiSelect div[data-baseweb="select"]>div{border-radius:12px!important;border-color:#ead9de!important}
[data-testid="stExpander"]{border:1px solid var(--line);border-radius:14px;background:#fff}
hr{border-color:#efdee2!important}
@media(max-width:768px){.block-container{padding:1rem 1rem 3rem}.hero{padding:2rem 1.35rem;border-radius:22px}.hero h1{font-size:2.65rem!important}.hero:after{font-size:13rem;right:-2%;top:12%}h1{font-size:2.1rem!important}}
</style>
""", unsafe_allow_html=True)

def normalize(s):
    return re.sub(r"\s+", " ", str(s or "")).strip().lower()

def product_frame():
    return pd.DataFrame(PRODUCTS)

def infer_ingredient_function(text):
    t = normalize(text)
    known = {
        "niacinamide": "Supports skin barrier and helps improve uneven tone; results depend on concentration and formulation.",
        "hyaluronic acid": "Humectant that attracts water to help hydrate the skin.",
        "sodium hyaluronate": "Humectant form of hyaluronic acid used for hydration.",
        "glycerin": "Humectant that attracts water and supports skin hydration.",
        "panthenol": "Pro-vitamin B5; skin-conditioning and soothing support.",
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
        "panthenol": "Skin-conditioning and hydration support."
    }
    found=[]
    for key, desc in known.items():
        if key in t and desc not in found:
            found.append(desc)
    return found

def concern_matches(product, concerns):
    blob = normalize(product["product"] + " " + product["ingredients"] + " " + product["skin_type"])
    tags = {
        "Acne & clogged pores": ["acne", "blemish", "salicylic", "sulfur", "pore", "sebum", "breakout"],
        "Dark spots & post-acne marks": ["dark spot", "uneven tone", "brightening", "niacinamide", "arbutin", "tranexamic", "post-breakout"],
        "Dryness & dehydration": ["dry", "dehydrat", "hydrating", "hyaluronic", "glycerin", "moistur", "ceramide"],
        "Sensitivity & redness": ["sensitive", "soothing", "cica", "centella", "oat", "panthenol", "allantoin", "calming"],
        "Dullness & rough texture": ["dull", "rough", "texture", "aha", "bha", "glycolic", "mandelic", "exfoliat"],
        "Fine lines & ageing": ["retinol", "peptide", "collagen", "bakuchiol", "fine line", "ageing", "aging"]
    }
    return [c for c in concerns if any(term in blob for term in tags.get(c, []))]

def score_product(p, skin_type, concerns, sensitivity, budget):
    score=0
    stxt=normalize(p["skin_type"])
    if skin_type.lower() in stxt:
        score += 4
    elif skin_type=="Combination" and ("normal" in stxt or "oily" in stxt):
        score += 1
    elif skin_type=="Not sure":
        score += 1
    matched=concern_matches(p, concerns)
    score += 2*len(matched)
    blob=normalize(p["product"]+" "+p["ingredients"]+" "+p["skin_type"])
    if sensitivity=="Very sensitive":
        if any(x in blob for x in ["sensitive","soothing","centella","cica","oat","panthenol","allantoin"]):
            score += 2
        if any(x in blob for x in ["glycolic","aha","bha","retinol","peeling","exfoliat","scrub"]):
            score -= 4
    elif sensitivity=="Somewhat sensitive":
        if any(x in blob for x in ["glycolic","aha","bha","retinol","peeling","exfoliat","scrub"]):
            score -= 2
    return score, matched

def show_product_card(p, matched=None):
    """Premium editorial product card; never invents missing price or imagery."""
    product = str(p.get("product", "Product"))
    brand = str(p.get("brand", "Malaysian brand"))
    category = str(p.get("category", "Skincare"))
    ingredients = str(p.get("ingredients", "Not provided in the catalogue"))
    skin_type = str(p.get("skin_type", "Not specified"))
    with st.container(border=True):
        left, right = st.columns([5, 1])
        with left:
            st.markdown(f'<div class="section-kicker">{brand}</div><h3 style="margin:.1rem 0 .35rem">{product}</h3><span class="pill">{category}</span>', unsafe_allow_html=True)
            if matched:
                st.markdown(" ".join(f'<span class="pill">{c}</span>' for c in matched), unsafe_allow_html=True)
        with right:
            st.markdown('<div style="text-align:right;font-size:1.8rem">✿</div><div style="text-align:right;color:#9a7884;font-size:.72rem">JELITA PICK</div>', unsafe_allow_html=True)
        st.divider()
        st.markdown("**Ingredient information**")
        if "not provided" in ingredients.lower():
            st.caption("Ingredient list has not been provided in the current catalogue.")
        else:
            st.write(ingredients)
        st.caption(f"Skin-type guidance: {skin_type}")
        funcs = infer_ingredient_function(ingredients)
        if funcs:
            with st.expander("Explore ingredient functions"):
                for f in funcs:
                    st.write("• " + f)

def get_openai_api_key():
    """Read the API key from Streamlit secrets first, then environment."""
    try:
        key = st.secrets.get("OPENAI_API_KEY", "")
    except Exception:
        key = ""
    return key or os.getenv("OPENAI_API_KEY", "")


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
    model = os.getenv("JELITA_VISION_MODEL", os.getenv("SKINMATCH_VISION_MODEL", "gpt-5.5"))
    prompt = """You are the visual-observation component of JELITA, a cosmetic skincare education tool.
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
                {"type": "input_image", "image_url": data_url, "detail": "high"}
            ]
        }]
    )
    return response.output_text




# -------------------- JELITA ADVANCED FEATURES --------------------
DB_PATH = Path(__file__).with_name("jelita_progress.db")

def init_progress_db():
    """Create a small local SQLite database for prototype progress records."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_date TEXT NOT NULL,
                blemishes INTEGER,
                redness INTEGER,
                oiliness INTEGER,
                dryness INTEGER,
                dark_spots INTEGER,
                texture INTEGER,
                routine_notes TEXT,
                general_notes TEXT,
                photo BLOB
            )
        """)
        conn.commit()

def save_progress_record(record_date, ratings, routine_notes, general_notes, photo_bytes=None):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO progress
            (record_date, blemishes, redness, oiliness, dryness, dark_spots, texture,
             routine_notes, general_notes, photo)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            str(record_date), ratings["Blemishes"], ratings["Redness"],
            ratings["Oiliness"], ratings["Dryness"], ratings["Dark spots"],
            ratings["Texture"], routine_notes, general_notes, photo_bytes
        ))
        conn.commit()

def load_progress_records():
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(
            "SELECT id, record_date, blemishes, redness, oiliness, dryness, dark_spots, texture, routine_notes, general_notes FROM progress ORDER BY record_date DESC, id DESC",
            conn
        )

def get_product_role(product):
    """Map catalogue category text to a routine step without guessing ingredients."""
    category = normalize(product.get("category", ""))
    name = normalize(product.get("product", ""))
    if "sunscreen" in category or "sun shield" in name or "sunscreen" in name:
        return "Sunscreen"
    if "cleanser" in category or "cleansing" in name or "foam cleanser" in name:
        return "Cleanser"
    if "toner" in category or "essence" in category or "mist" in category:
        return "Toner / essence"
    if "serum" in category or "ampoule" in category or "treatment" in category:
        return "Serum / treatment"
    if "moistur" in category or "cream" in name or "gel cream" in name:
        return "Moisturiser"
    return "Other"

def routine_candidates(profile):
    """Return catalogue-backed routine candidates, with conservative category selection."""
    candidates = {k: [] for k in ["Cleanser", "Toner / essence", "Serum / treatment", "Moisturiser", "Sunscreen"]}
    for product in PRODUCTS:
        role = get_product_role(product)
        if role not in candidates:
            continue
        score, matched = score_product(
            product, profile.get("skin_type", "Not sure"),
            profile.get("concerns", []), profile.get("sensitivity", "Not sure"),
            profile.get("budget", "")
        )
        blob = normalize(product.get("product", "") + " " + product.get("ingredients", ""))
        avoid_terms = [x.strip().lower() for x in re.split(r"[,;]", profile.get("avoid", "")) if x.strip()]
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

def safe_chat_answer(question, profile=None):
    """Catalogue-grounded AI response. Requires an API key and OpenAI Python package."""
    from openai import OpenAI
    catalogue_excerpt = []
    for p in PRODUCTS:
        catalogue_excerpt.append({
            "brand": p.get("brand"),
            "product": p.get("product"),
            "category": p.get("category"),
            "ingredients": p.get("ingredients"),
            "skin_type_guidance": p.get("skin_type")
        })
    context = json.dumps(catalogue_excerpt, ensure_ascii=False)
    profile_text = json.dumps(profile or {}, ensure_ascii=False)
    client = OpenAI(api_key=get_openai_api_key())
    model = os.getenv("JELITA_CHAT_MODEL", "gpt-5.5")
    response = client.responses.create(
        model=model,
        store=False,
        input=[
            {
                "role": "system",
                "content": (
                    "You are JELITA AI Assistant, a cautious skincare education assistant. "
                    "Use the supplied catalogue as the ONLY source for product-specific facts. "
                    "Recommend only Malaysian products listed in this catalogue. Never invent products, "
                    "ingredients, prices, concentrations, ratings, or claims. If a field says 'Not provided' "
                    "or is absent, say the information is unavailable. You may explain general skincare concepts, "
                    "but clearly distinguish general education from catalogue facts. Do not diagnose diseases, "
                    "prescribe treatment, or claim certainty from selfies. Flag uncertainty and advise professional "
                    "assessment for severe, persistent, painful or worsening symptoms. Avoid giving medical advice. "
                    f"User profile, if supplied: {profile_text}. Catalogue data: {context}"
                )
            },
            {"role": "user", "content": question}
        ]
    )
    return response.output_text

# ------------------ END ADVANCED FEATURE HELPERS ------------------


# ------------------ JELITA 2.0 NAVIGATION ------------------
st.sidebar.markdown("## JELITA")
st.sidebar.caption("YOUR SKIN, YOUR GLOW")
st.sidebar.markdown("<div style='height:1px;background:#ead7dd;margin:.7rem 0 1rem'></div>", unsafe_allow_html=True)
page=st.sidebar.radio("Explore",["Home","Product Directory","Ingredient Explorer","AI Skin Analysis","Skincare Routine","Product Comparison","Skin Progress Tracker","JELITA AI Assistant","Sunscreen Reminder"],label_visibility="collapsed")
st.sidebar.markdown("<div style='height:1px;background:#ead7dd;margin:1rem 0'></div>", unsafe_allow_html=True)
st.sidebar.caption(f"{len(PRODUCTS)} catalogue entries · Malaysian brands")
st.sidebar.caption("A discovery space for local skincare.")

if page=="Home":
    brands = sorted(set(p["brand"] for p in PRODUCTS))
    st.markdown("""
    <div class="hero">
      <div class="eyebrow">A more thoughtful way to discover skincare</div>
      <h1>Your skin deserves the right care.</h1>
      <p>Discover Malaysian skincare, understand what goes into your products, and build a routine around your skin concerns — all in one place.</p>
      <span class="hero-note">✦ Made for the Malaysian skincare community</span>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('<div class="section-kicker">Explore with confidence</div>', unsafe_allow_html=True)
    m1,m2,m3=st.columns(3)
    m1.metric("Products in catalogue",len(PRODUCTS))
    m2.metric("Malaysian brands",len(brands))
    m3.metric("Ways to explore",9)
    st.markdown("### Find your way around JELITA")
    f1,f2,f3=st.columns(3)
    with f1:
        st.markdown('<div class="feature-card"><div class="feature-icon">✿</div><h3>Discover local skincare</h3><p>Browse Malaysian brands and explore products by category, skin guidance and ingredient information.</p></div>',unsafe_allow_html=True)
    with f2:
        st.markdown('<div class="feature-card"><div class="feature-icon">⌕</div><h3>Understand ingredients</h3><p>Explore common skincare ingredients and find catalogue products that mention them.</p></div>',unsafe_allow_html=True)
    with f3:
        st.markdown('<div class="feature-card"><div class="feature-icon">✧</div><h3>Build your routine</h3><p>Use the skin questionnaire and catalogue-based tools to organise a simple AM and PM routine.</p></div>',unsafe_allow_html=True)
    st.markdown("### Meet the Malaysian brands")
    st.markdown(" ".join(f'<span class="brand-chip">{b}</span>' for b in brands),unsafe_allow_html=True)
    st.markdown("### Start exploring")
    a,b=st.columns(2)
    with a:
        st.info("**New to JELITA?** Start with the Product Directory to discover local cleansers, toners, serums, moisturisers and sunscreens.")
    with b:
        st.warning("**A note on accuracy:** Prices and complete ingredient lists are shown only when verified data is available. Skin tools provide educational guidance, not medical diagnosis.")

elif page=="Product Directory":
    st.title("Discover Malaysian skincare")
    st.caption("Explore local brands, compare product information and find options that match your interests.")
    df=product_frame()
    a,b,c=st.columns(3)
    query=a.text_input("Search product, brand or ingredient")
    brands=["All brands"]+sorted(df.brand.unique().tolist())
    brand=b.selectbox("Brand",brands)
    categories=["All categories"]+sorted(df.category.unique().tolist())
    category=c.selectbox("Product category",categories)
    d,e=st.columns(2)
    skin_filter=d.selectbox("Skin type guidance",["Any"]+["Oily","Dry","Combination","Normal","Sensitive","Acne"])
    ingredient_filter=e.text_input("Filter by ingredient")
    if brand!="All brands": df=df[df.brand==brand]
    if category!="All categories": df=df[df.category==category]
    if query:
        mask=df.apply(lambda r: query.lower() in " ".join(map(str,r.values)).lower(),axis=1)
        df=df[mask]
    if ingredient_filter:
        df=df[df.ingredients.str.contains(ingredient_filter,case=False,na=False)]
    if skin_filter!="Any":
        df=df[df.skin_type.str.contains(skin_filter,case=False,na=False)]
    st.caption(f"{len(df)} matching products")
    for _,r in df.iterrows():
        show_product_card(r.to_dict())

elif page=="Ingredient Explorer":
    st.title("The ingredient edit")
    st.write("Search an ingredient to see which catalogue products mention it and what its general cosmetic role may be.")
    df=product_frame()
    all_text=" ".join(df.ingredients.tolist()).lower()
    common=["Niacinamide","Hyaluronic Acid","Glycerin","Panthenol","Centella Asiatica","Ceramide","Salicylic Acid","Glycolic Acid","Mandelic Acid","Retinol","Alpha-Arbutin","Tranexamic Acid","Vitamin C","Squalane","Allantoin","Sulfur","Zinc Oxide"]
    selected=st.selectbox("Choose an ingredient",common)
    custom=st.text_input("Or type another ingredient")
    term=custom.strip() if custom.strip() else selected
    matches=df[df.ingredients.str.contains(re.escape(term),case=False,na=False)]
    funcs=infer_ingredient_function(term)
    if funcs:
        for f in funcs: st.info(f)
    else:
        st.warning("No general function note is available in this prototype. Check the exact ingredient name and reliable product/ingredient documentation.")
    st.subheader(f"Products mentioning {term}")
    st.caption(f"{len(matches)} catalogue matches")
    for _,r in matches.iterrows():
        show_product_card(r.to_dict())

elif page=="AI Skin Analysis":
    st.title("AI Skin Analysis")
    st.write("Combine a selfie-based visual review with a skin questionnaire for more useful, cautious product matching.")
    st.warning("This is a cosmetic education prototype, not a medical device. Photo observations are not diagnoses and cannot reliably determine skin type, hydration, oil production, or skin-barrier health.")

    st.subheader("1. Upload a clear face photo")
    photo = st.file_uploader("Choose a selfie (JPG, JPEG, PNG or WEBP)", type=["jpg", "jpeg", "png", "webp"], key="skin_photo")
    if photo is not None and len(photo.getvalue()) > 8 * 1024 * 1024:
        st.error("Please upload an image smaller than 8 MB.")
        photo = None
    if photo is not None:
        st.image(photo, caption="Photo preview — use even natural lighting, no beauty filter, and a clear front-facing image.", width=300)
    photo_consent = st.checkbox("I consent to transmitting this photo to the OpenAI API for visual analysis. The app resizes it in memory and does not write it to disk.", value=False)
    st.caption("Do not upload a photo of someone else without their permission. If you do not consent, leave the box unticked and use the questionnaire only.")

    st.subheader("2. Complete your skin questionnaire")
    st.write("Answer based on how your skin usually behaves, not just how it feels today.")
    with st.form("skin_quiz"):

        skin=st.radio("1. How does your skin usually feel by midday?",["Oily all over","Oily T-zone, normal/dry cheeks","Tight or flaky","Comfortable, not too oily or dry","Not sure"])
        concerns=st.multiselect("2. What are your main skin concerns? (Choose up to 3)",[
            "Acne & clogged pores","Dark spots & post-acne marks","Dryness & dehydration",
            "Sensitivity & redness","Dullness & rough texture","Fine lines & ageing"])
        sensitivity=st.radio("3. How does your skin react to new products?",["Very sensitive","Somewhat sensitive","Usually tolerates products","Not sure"])
        breakouts=st.selectbox("4. How often do you experience breakouts?",["Frequently","Sometimes","Rarely","Never"])
        budget=st.select_slider("5. Preferred budget per product (RM)",options=["Below RM30","RM30–RM60","RM60–RM100","RM100+"])
        avoid=st.text_input("6. Any ingredients you know you want to avoid? (optional)")
        submitted=st.form_submit_button("Analyse my skin + get recommendations",type="primary")
    if submitted:
        if skin=="Oily all over": skin_type="Oily"
        elif skin=="Oily T-zone, normal/dry cheeks": skin_type="Combination"
        elif skin=="Tight or flaky": skin_type="Dry"
        elif skin=="Comfortable, not too oily or dry": skin_type="Normal"
        else: skin_type="Not sure"
        st.session_state["skin_result"]={"skin_type":skin_type,"concerns":concerns,"sensitivity":sensitivity,"breakouts":breakouts,"budget":budget,"avoid":avoid}
        st.session_state.pop("skin_photo_analysis", None)
        if photo is not None and photo_consent:
            api_key = get_openai_api_key()
            if not api_key:
                st.session_state["skin_photo_error"] = "No OpenAI API key is configured. Add OPENAI_API_KEY to your environment or Streamlit secrets, then run the analysis again."
            else:
                try:
                    with st.spinner("Reviewing visible features in your photo…"):
                        st.session_state["skin_photo_analysis"] = analyze_skin_photo(photo)
                    st.session_state.pop("skin_photo_error", None)
                except Exception as exc:
                    st.session_state["skin_photo_error"] = f"Photo analysis could not be completed: {exc}"
        elif photo is not None and not photo_consent:
            st.session_state["skin_photo_error"] = "Photo analysis was skipped because consent was not given. Your questionnaire results are still available."
        else:
            st.session_state.pop("skin_photo_error", None)
    result=st.session_state.get("skin_result")
    if result:
        st.divider()
        st.subheader("Your combined analysis")
        photo_report = st.session_state.get("skin_photo_analysis")
        photo_error = st.session_state.get("skin_photo_error")
        if photo_report:
            st.markdown("#### AI photo observations")
            st.markdown(photo_report)
            st.caption("AI-generated visual observations only. Lighting, camera processing, makeup and image quality can affect results.")
        elif photo_error:
            st.info(photo_error)
        elif photo is None:
            st.info("No selfie was uploaded. Your questionnaire-only result is shown below.")
        st.markdown("#### Questionnaire-based skin profile")
        st.success(f"Likely skin type: {result['skin_type']}")
        st.write("**Main concerns:** "+(", ".join(result["concerns"]) if result["concerns"] else "Not specified"))
        st.write(f"**Sensitivity:** {result['sensitivity']} · **Breakouts:** {result['breakouts']} · **Budget:** {result['budget']}")
        df=product_frame()
        ranked=[]
        for p in PRODUCTS:
            score,matched=score_product(p,result["skin_type"],result["concerns"],result["sensitivity"],result["budget"])
            if result["breakouts"]=="Frequently" and any(k in normalize(p["product"]+" "+p["ingredients"]) for k in ["acne","blemish","salicylic","sulfur","pore"]):
                score+=2
            if result["avoid"] and result["avoid"].strip().lower() in normalize(p["product"]+" "+p["ingredients"]):
                continue
            if score>0: ranked.append((score,p,matched))
        ranked.sort(key=lambda x:x[0],reverse=True)
        st.subheader("Suggested local products")
        st.caption("Matches are based on wording in the supplied catalogue. They are suggestions to investigate, not a guarantee of compatibility.")
        if ranked:
            for score,p,matched in ranked[:12]:
                show_product_card(p,matched)
        else:
            st.warning("No confident catalogue match. Try removing filters or adding more product information.")
        st.caption("The selected budget is recorded but prices are not present in the source catalogue, so price filtering is not applied.")
        st.warning("This questionnaire is not a medical diagnosis. If you have persistent, painful or worsening skin symptoms, consult a qualified dermatologist. Patch test new products.")


elif page=="Skincare Routine":
    st.title("Your skincare ritual")
    st.write("Generate a simple AM and PM routine using products in the JELITA Malaysian skincare catalogue.")
    profile = st.session_state.get("skin_result")
    if not profile:
        st.info("Complete AI Skin Analysis first so the routine can use your questionnaire profile. You can also create a basic profile below.")
        with st.form("routine_profile_form"):
            routine_skin = st.selectbox("Your skin type / usual skin feel", ["Not sure", "Oily", "Combination", "Dry", "Normal"])
            routine_concerns = st.multiselect("Main concerns", [
                "Acne & clogged pores", "Dark spots & post-acne marks",
                "Dryness & dehydration", "Sensitivity & redness",
                "Dullness & rough texture", "Fine lines & ageing"
            ])
            routine_sensitivity = st.selectbox("Sensitivity", ["Not sure", "Very sensitive", "Somewhat sensitive", "Usually tolerates products"])
            routine_avoid = st.text_input("Ingredients to avoid (comma-separated)")
            routine_submit = st.form_submit_button("Build my routine", type="primary")
        if routine_submit:
            profile = {
                "skin_type": routine_skin, "concerns": routine_concerns,
                "sensitivity": routine_sensitivity, "avoid": routine_avoid,
                "budget": "Not specified", "breakouts": "Not specified"
            }
            st.session_state["routine_profile"] = profile
    else:
        st.success(f"Using your questionnaire profile: {profile.get('skin_type', 'Not sure')} skin")
        st.caption("You can update your profile from AI Skin Analysis.")
    profile = profile or st.session_state.get("routine_profile")
    if profile:
        candidates = routine_candidates(profile)
        st.subheader("Morning routine (AM)")
        am_steps = ["Cleanser", "Toner / essence", "Serum / treatment", "Moisturiser", "Sunscreen"]
        for idx, role in enumerate(am_steps, 1):
            st.markdown(f"**{idx}. {role}**")
            if role == "Toner / essence":
                st.caption("Optional — skip this step if you prefer a simpler routine.")
            options = candidates.get(role, [])
            if role == "Sunscreen":
                options = candidates.get(role, [])
            if options:
                for score, product, matched in options[:1]:
                    show_product_card(product, matched)
                    st.caption("Catalogue match only. Follow the product label and patch test new products.")
            else:
                st.info(f"No suitable {role.lower()} entry could be identified from the available catalogue data. Do not substitute an unverified product.")
        st.divider()
        st.subheader("Evening routine (PM)")
        pm_steps = ["Cleanser", "Toner / essence", "Serum / treatment", "Moisturiser"]
        for idx, role in enumerate(pm_steps, 1):
            st.markdown(f"**{idx}. {role}**")
            options = candidates.get(role, [])
            if options:
                for score, product, matched in options[:1]:
                    show_product_card(product, matched)
            else:
                st.info(f"No catalogue match found for {role.lower()}.")
        st.warning("Routine suggestions are catalogue-based and are not medical prescriptions. Introduce products gradually. Avoid starting several exfoliating or strong active products at the same time, especially if your skin is sensitive.")
        st.caption("The routine generator does not infer missing ingredients or guarantee that products can be layered together. Check the complete product label before use.")

elif page=="Product Comparison":
    st.title("Compare your favourites")
    st.write("Compare 2–4 products using information available in the JELITA catalogue.")
    df_compare = product_frame().copy()
    labels = [f"{row['product']} — {row['brand']}" for _, row in df_compare.iterrows()]
    selected_labels = st.multiselect("Select products to compare", labels, max_selections=4)
    if len(selected_labels) < 2:
        st.info("Select at least two products to start comparing.")
    else:
        selected_products = []
        for label in selected_labels:
            idx = labels.index(label)
            selected_products.append(df_compare.iloc[idx].to_dict())
        compare_rows = []
        fields = [
            ("Brand", "brand"), ("Product", "product"), ("Category", "category"),
            ("Ingredients", "ingredients"), ("Skin-type guidance", "skin_type")
        ]
        for label, key in fields:
            compare_rows.append([label] + [str(p.get(key) or "Not provided") for p in selected_products])
        st.dataframe(
            pd.DataFrame(compare_rows, columns=["Information"] + [p["product"] for p in selected_products]),
            use_container_width=True, hide_index=True
        )
        st.subheader("Ingredient overlap")
        ingredient_sets = []
        for p in selected_products:
            raw = str(p.get("ingredients", ""))
            if "not provided" in raw.lower():
                ingredient_sets.append(None)
            else:
                ingredient_sets.append({x.strip().lower() for x in raw.split(",") if x.strip()})
        if any(s is None for s in ingredient_sets):
            st.warning("At least one selected product has an incomplete ingredient list. Ingredient overlap cannot be compared reliably.")
        else:
            common_ingredients = set.intersection(*ingredient_sets) if ingredient_sets else set()
            if common_ingredients:
                st.write("**Ingredients listed in every selected product:** " + ", ".join(sorted(common_ingredients)))
            else:
                st.write("No identical ingredient names were found across every selected product.")
            for product, ingredients in zip(selected_products, ingredient_sets):
                unique = ingredients - common_ingredients
                with st.expander(f"Ingredients listed for {product['product']}"):
                    st.write(", ".join(sorted(ingredients)) if ingredients else "Not provided")
                    st.caption("Listed ingredients not shared by every selected product: " +
                               (", ".join(sorted(unique)) if unique else "None identified"))
        st.caption("This comparison reports catalogue data only. It does not rank product efficacy or determine which product is universally best.")

elif page=="Skin Progress Tracker":
    st.title("Your skin journal")
    st.write("Record your own observations over time. This tool does not diagnose or medically assess your skin.")
    init_progress_db()
    with st.form("progress_entry_form"):
        record_date = st.date_input("Record date", value=datetime.now().date())
        st.caption("Rate what you observe today: 0 = none / not noticeable, 5 = very noticeable. These are personal tracking scores, not clinical measurements.")
        cols = st.columns(3)
        metric_names = ["Blemishes", "Redness", "Oiliness", "Dryness", "Dark spots", "Texture"]
        ratings = {}
        for i, metric in enumerate(metric_names):
            with cols[i % 3]:
                ratings[metric] = st.slider(metric, 0, 5, 0, key=f"progress_{metric}")
        routine_notes = st.text_input("Products or routine used (optional)")
        general_notes = st.text_area("Notes / reactions / changes (optional)")
        progress_photo = st.file_uploader("Optional progress photo (JPG/PNG)", type=["jpg", "jpeg", "png"], key="progress_photo")
        save_entry = st.form_submit_button("Save progress record", type="primary")
    if save_entry:
        photo_bytes = progress_photo.getvalue() if progress_photo else None
        if photo_bytes and len(photo_bytes) > 5 * 1024 * 1024:
            st.error("Photo is larger than 5 MB. Please upload a smaller image.")
        else:
            save_progress_record(record_date, ratings, routine_notes, general_notes, photo_bytes)
            st.success("Progress record saved to the local SQLite database.")
            st.rerun()
    records = load_progress_records()
    if not records.empty:
        st.subheader("Your progress history")
        st.dataframe(records.drop(columns=["id"]), use_container_width=True, hide_index=True)
        chart_data = records.sort_values("record_date").set_index("record_date")[["blemishes", "redness", "oiliness", "dryness", "dark_spots", "texture"]]
        st.line_chart(chart_data)
        st.caption("Charts show only the scores you entered. A lower or higher score is not a medical conclusion.")
        with st.expander("Delete all local progress records"):
            st.warning("This permanently deletes all progress records stored in this local prototype database.")
            if st.button("Delete all records", type="secondary"):
                with sqlite3.connect(DB_PATH) as conn:
                    conn.execute("DELETE FROM progress")
                    conn.commit()
                st.success("Local progress records deleted.")
                st.rerun()
    else:
        st.info("No progress records yet. Add your first entry above.")
    st.warning("Privacy note: records and optional photos are stored in a local SQLite file beside this Python script. This is suitable only for a local prototype, not a secure multi-user production service. Do not use a shared computer for sensitive records.")

elif page=="JELITA AI Assistant":
    st.title("Talk skincare with JELITA")
    st.write("Ask about ingredients, products in the JELITA catalogue, or how to organise a simple routine.")
    st.info("Product-specific answers are restricted to the catalogue. The assistant is educational and cannot diagnose skin conditions.")
    if "jelita_chat" not in st.session_state:
        st.session_state["jelita_chat"] = []
    for message in st.session_state["jelita_chat"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    user_question = st.chat_input("Ask JELITA about skincare...")
    if user_question:
        st.session_state["jelita_chat"].append({"role": "user", "content": user_question})
        with st.chat_message("user"):
            st.markdown(user_question)
        with st.chat_message("assistant"):
            if not get_openai_api_key():
                answer = "The AI assistant needs an OpenAI API key. Set OPENAI_API_KEY as an environment variable or Streamlit secret, then restart the app."
                st.info(answer)
            else:
                try:
                    with st.spinner("Checking the JELITA catalogue..."):
                        answer = safe_chat_answer(user_question, st.session_state.get("skin_result"))
                    st.markdown(answer)
                except Exception as exc:
                    answer = f"I couldn't complete that response. Please check your API configuration and try again. Technical detail: {exc}"
                    st.error(answer)
        st.session_state["jelita_chat"].append({"role": "assistant", "content": answer})
    if st.button("Clear chat history"):
        st.session_state["jelita_chat"] = []
        st.rerun()


elif page=="Sunscreen Reminder":
    st.title("A little sunscreen reminder")
    st.write("Set a reminder interval for reapplying sunscreen during outdoor exposure.")
    st.info("General guidance: reapply sunscreen about every 2 hours when outdoors, and after swimming, sweating heavily or towel-drying. Follow the product label.")
    interval=st.select_slider("Remind me every",options=[60,90,120,150,180],value=120,format_func=lambda x:f"{x} minutes")
    label=st.text_input("Reminder label",value="Time to reapply sunscreen!")
    if st.button("Enable browser reminder",type="primary"):
        components.html(f"""
        <div style="font-family:Arial,sans-serif;padding:12px;border-radius:12px;background:#eef4ec;color:#263b2e">
          <b>☀️ Sunscreen reminder is being set</b>
          <p id="status">Requesting browser notification permission…</p>
          <p style="font-size:12px">Keep this website tab open for reminders. Your browser may block notifications if permission is denied.</p>
        </div>
        <script>
        const status=document.getElementById('status');
        const msg={json.dumps(label)};
        const mins={int(interval)};
        if (!('Notification' in window)) {{
          status.textContent='This browser does not support web notifications. Keep this tab open and use the on-screen reminder instead.';
        }} else {{
          Notification.requestPermission().then(permission => {{
            if(permission==='granted') {{
              status.textContent='Enabled: reminder every '+mins+' minutes while this page stays open.';
              setTimeout(() => new Notification('JELITA',{{body:msg}}), mins*60000);
              setInterval(() => new Notification('JELITA',{{body:msg}}), mins*60000);
            }} else {{
              status.textContent='Notifications were not allowed. Enable notifications in your browser settings.';
            }}
          }});
        }}
        </script>
        """,height=150)
    st.caption("Prototype limitation: browser reminders work only while this page is open and the browser allows notifications. Reliable reminders when the website is closed require a deployed PWA with push notifications and a backend service.")
    st.subheader("Sunscreen basics")
    st.write("- Apply enough sunscreen evenly to exposed skin.")
    st.write("- Reapply approximately every 2 hours outdoors.")
    st.write("- Reapply after swimming, heavy sweating or towel-drying.")
    st.write("- Use shade, clothing and a hat as additional sun protection.")

st.sidebar.divider()
st.sidebar.caption("JELITA · Your Skin, Your Glow")
