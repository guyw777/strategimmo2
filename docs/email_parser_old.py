
def email_parser(self, email_html):
    """
    Parses the email content and extracts structured information.
    """
    try:
        parsed_data = {}
        # Use regular expressions to extract data
        prenom_match = re.search(r"<span style=\"color:#8191a0\">Prénom : </span><strong>(.?)</strong>",
                                 email_html)
        nom_match = re.search(r"<span style=\"color:#8191a0\">Nom : </span><strong>(.?)</strong>", email_html)
        email_match = re.search(r"<span style=\"color:#8191a0\">E-mail : </span><strong>(.?)</strong>", email_html)
        telephone_match = re.search(r"<span style=\"color:#8191a0\">Téléphone : </span><strong>(.?)</strong>",
                                    email_html)
        ville_match = re.search(r"<span style=\"color:#8191a0\">Ville : </span><strong>(.?)</strong>", email_html)
        details_match = re.search(r"<b>(.?)</b><br>", email_html)  # Improved details extraction
        prix_match = re.search(r"<b><span style=\"color:#1a1a1a\">(.?)</span></b>",
                               email_html)  # Improved price extraction with span and style
        if prix_match:  # Check if a match was found first
            prix = prix_match.group(1)  # Extract the matched string
            # print(prix.type())
            parsed_data["Prix"] = prix.replace("\xa0", " ").strip()
        else:
            parsed_data["Prix"] = None
        reference_match = re.search(r"<span style=\"color:#8191a0\">Référence : </span>(.?)</p>",
                                    email_html)  # FIX: Capture until </p>
        lien_match = re.search(r"<span style=\"color:#8191a0\">Lien : </span><a href=\"(.*?)\">", email_html)
        parsed_data["Prénom"] = prenom_match.group(1).strip() if prenom_match else None
        parsed_data["Nom"] = nom_match.group(1).strip() if nom_match else None
        parsed_data["E-mail"] = email_match.group(1).strip() if email_match else None
        parsed_data["Téléphone"] = telephone_match.group(1).strip() if telephone_match else None
        parsed_data["Ville"] = ville_match.group(1).strip() if ville_match else None
        parsed_data["Détails"] = details_match.group(1).strip() if details_match else None
        # parsed_data["Prix"] = prix_match.group(1).strip() if prix_match else None # Extract price
        parsed_data["Référence"] = reference_match.group(1).strip() if reference_match else None
        parsed_data["Lien"] = lien_match.group(1).strip() if lien_match else None
        print('parsed_data:')
        print(parsed_data)
        return parsed_data

    except Exception as e:
        print(f"Error parsing email: {e}")  # Handle exceptions gracefully
        return None