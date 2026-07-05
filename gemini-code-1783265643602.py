python_script = """import os
import re

def build_html_fragments(input_filename="otthoni_kisokos_vegleges.html"):
    # 1. Ellenőrizzük, hogy létezik-e a fájl
    if not os.path.exists(input_filename):
        print(f"Hiba: Nem található a fájl: {input_filename}")
        return
        
    with open(input_filename, "r", encoding="utf-8") as file_handle:
        html_content = file_handle.read()

    # 2. Szigorú vágás kizárólag a garantált fő szekció kommentek mentén
    # Ez a regex elkerüli az üres és végtelen ciklusos hibákat
    split_pattern = r''
    split_parts = re.split(split_pattern, html_content, flags=re.DOTALL)

    if len(split_parts) < 2:
        print("Hiba: Nem találhatók a FŐ RÉSZ kommentek a fájlban.")
        return

    head_html = split_parts[0]
    html_sections = split_parts[1:]

    # 3. A lezáró tagek leválasztása az utolsó szekcióról
    last_section_html = html_sections[-1]
    
    # Biztonságos visszakeresés a bezáró div-ekre
    tail_index = last_section_html.rfind('</div>')
    if tail_index != -1:
        # Pár karaktert érdemes visszalépni az esetleges extra lezárásokhoz, 
        # de a legegyszerűbb, ha fixen pótoljuk a HTML végét
        html_sections[-1] = last_section_html[:tail_index]
    
    tail_html = "\\n    </div>\\n</body>\\n</html>"

    output_filenames = []

    # 4. Fájlok legenerálása
    for section_html in html_sections:
        section_html = section_html.strip()
        if not section_html:
            continue
            
        title_regex_match = re.search(r'<summary>(.*?)</summary>', section_html)
        if title_regex_match:
            title_text_raw = title_regex_match.group(1).strip()
            clean_title = title_text_raw.replace("'", "")
            target_filename = clean_title.replace(".", " -", 1) + ".html"
        else:
            target_filename = "ismeretlen_szekcio.html"
            
        output_filenames.append(target_filename)
        
        with open(target_filename, "w", encoding="utf-8") as out_file_handle:
            out_file_handle.write(head_html + "\\n" + section_html + "\\n" + tail_html)
        
        print(f"Létrehozva: {target_filename}")

    # 5. Index.html legenerálása JS fetch betöltéssel
    index_page_content = head_html
    index_page_content += "        \\n"
    index_page_content += '        <div id="dynamic-content"></div>\\n'
    
    js_script = '''
    <script>
    document.addEventListener("DOMContentLoaded", () => {
        const fetch_files = [''' + ", ".join([f"'{f}'" for f in output_filenames]) + '''];
        const target_container = document.getElementById('dynamic-content');
        
        Promise.all(fetch_files.map(file_item => fetch(file_item).then(response_obj => {
            if(!response_obj.ok) throw new Error('Hálózati hiba: ' + response_obj.status);
            return response_obj.text();
        })))
        .then(html_strings => {
            html_strings.forEach(html_str => {
                const dom_parser = new DOMParser();
                const parsed_doc = dom_parser.parseFromString(html_str, 'text/html');
                const main_group_div = parsed_doc.querySelector('.main-group');
                if(main_group_div) {
                    target_container.appendChild(main_group_div);
                }
            });
        })
        .catch(error_obj => {
            target_container.innerHTML = '<p style="color:#b91c1c; font-weight:bold; padding: 15px; border: 1px solid #fca5a5; border-radius: 8px; background: #fef2f2;">Hiba a fájlok betöltésekor! Ha a HTML fájlt közvetlenül a fájlrendszerből (file://) nyitottad meg, a böngésző CORS házirendje blokkolja a többi fájl beolvasását.<br><br>Megoldás: Futtass egy lokális webszervert a mappában (pl. <code>python -m http.server</code>) és nyisd meg a localhost:8000 címet a böngészőben.</p>';
        });
    });
    </script>
'''
    index_page_content += js_script + tail_html

    with open("index.html", "w", encoding="utf-8") as index_out_handle:
        index_out_handle.write(index_page_content)
        
    print("Létrehozva: index.html")

if __name__ == "__main__":
    build_html_fragments("otthoni_kisokos_vegleges.html")
"""

# Futtatás a szerveren az ellenőrzéshez (és a kódblokk UI előállításához)
with open("vegleges_script.py", "w", encoding="utf-8") as f:
    f.write(python_script)

import os
os.system("python3 vegleges_script.py")