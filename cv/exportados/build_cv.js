const {
  Document, Packer, Paragraph, TextRun, AlignmentType,
  BorderStyle, LevelFormat, convertInchesToTwip,
} = require("docx");

const GRAY = "595959";

const bullet = (text) => new Paragraph({
  numbering: { reference: "bullets", level: 0 },
  spacing: { after: 40 },
  children: [new TextRun({ text, size: 21 })],
});

const heading = (text) => new Paragraph({
  spacing: { before: 300, after: 120 },
  border: { bottom: { color: "AAAAAA", space: 3, style: BorderStyle.SINGLE, size: 4 } },
  children: [new TextRun({ text: text.toUpperCase(), bold: true, size: 21, characterSpacing: 20 })],
});

function job(rol, org, fechas, bullets) {
  return [
    new Paragraph({
      spacing: { before: 180, after: 0 },
      children: [new TextRun({ text: rol, bold: true, size: 22 })],
    }),
    new Paragraph({
      spacing: { after: 70 },
      children: [new TextRun({ text: `${org}  ·  ${fechas}`, size: 20, color: GRAY })],
    }),
    ...bullets.map(bullet),
  ];
}

const doc = new Document({
  styles: {
    default: {
      document: { run: { font: "Calibri", size: 21 } },
    },
  },
  numbering: {
    config: [{
      reference: "bullets",
      levels: [{
        level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: convertInchesToTwip(0.22), hanging: convertInchesToTwip(0.15) } } },
      }],
    }],
  },
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840 },
        margin: { top: 900, bottom: 900, left: 1080, right: 1080 },
      },
    },
    children: [
      new Paragraph({
        spacing: { after: 40 },
        children: [new TextRun({ text: "Pablo Jesús Lalli", bold: true, size: 40 })],
      }),
      new Paragraph({
        spacing: { after: 40 },
        children: [new TextRun({ text: "Abogado", size: 24, color: GRAY })],
      }),
      new Paragraph({
        spacing: { after: 60 },
        children: [new TextRun({
          text: "Florencio Varela, Buenos Aires  ·  +54 11 6516-5861  ·  pablo.lalli.14@gmail.com",
          size: 20, color: GRAY,
        })],
      }),

      heading("Perfil"),
      new Paragraph({
        spacing: { after: 60 },
        children: [new TextRun({
          text: "Abogado (UBA) con experiencia en el sector público, orientado a la protección de derechos "
            + "de niñas, niños y adolescentes y a la intervención en contextos de vulnerabilidad social. "
            + "Tramito expedientes administrativos y judiciales, redacto oficios y articulo con organismos "
            + "públicos, judiciales y territoriales. Trayectoria sostenida de trabajo con NNyA y en "
            + "promoción de derechos humanos, tanto desde el ejercicio profesional como desde la docencia "
            + "y la extensión universitaria. Maestría en Derecho Penal (UBA) en curso. Inglés C2.",
          size: 21,
        })],
      }),

      heading("Experiencia profesional"),
      ...job(
        "Abogado",
        "Consejo de los Derechos de Niñas, Niños y Adolescentes — GCABA",
        "Abril 2023 – Actualidad",
        [
          "Intervención en expedientes civiles vinculados a NNyA en situación de vulnerabilidad.",
          "Redacción de oficios administrativos y judiciales dirigidos a juzgados, fiscalías y organismos de niñez.",
          "Articulación con organismos públicos, judiciales y actores territoriales (escuelas, centros de salud, organizaciones comunitarias).",
          "Seguimiento de actuaciones y coordinación de intervenciones interdisciplinarias con equipos de psicología y trabajo social.",
        ],
      ),
      ...job(
        "Abogado",
        "Estudio Jurídico Lalli & Asociados",
        "Enero 2019 – Actualidad",
        [
          "Gestión integral de casos de Derecho de Familia, Penal y Civil.",
          "Redacción de escritos judiciales, negociación y asesoramiento directo a clientes.",
        ],
      ),
      ...job(
        "Abogado",
        "Cooperativa Damasco",
        "Febrero 2021 – Febrero 2022",
        [
          "Acompañamiento jurídico a personas en contextos de encierro domiciliario.",
          "Gestión de trámites ante organismos públicos y asesoramiento legal continuo, con enfoque interdisciplinario.",
        ],
      ),
      ...job(
        "Abogado",
        "Dirección de Género — Municipalidad de Florencio Varela",
        "Agosto 2017 – Febrero 2018",
        [
          "Asistencia técnico-jurídica en casos de violencia de género, con asesoramiento a víctimas.",
          "Articulación con Poder Judicial, fuerzas de seguridad y organismos de salud para la protección de derechos.",
        ],
      ),

      heading("Docencia y extensión en derechos humanos y niñez"),
      ...job(
        "Integrante de programas de extensión universitaria",
        "Universidad de Buenos Aires",
        "2016 – 2021",
        [
          "Participación sostenida en programas de promoción y protección de derechos humanos.",
          "Coordinación de actividades lúdico-educativas con población en contexto de vulnerabilidad.",
        ],
      ),
      ...job(
        "Docente",
        "Enseñá por Argentina",
        "2017 – 2018",
        [
          "Docencia en escuelas de la Ciudad de Buenos Aires con población en contexto de vulnerabilidad social.",
          "Programa de liderazgo educativo con selección competitiva y formación continua.",
        ],
      ),
      ...job(
        "Acompañamiento de programas socioeducativos",
        "Secretaría de Educación — Florencio Varela",
        "[COMPLETAR: años]",
        [
          "Acompañamiento de la participación de NNyA del distrito en actividades lúdico-educativas.",
        ],
      ),

      heading("Formación"),
      new Paragraph({ spacing: { after: 50 }, children: [
        new TextRun({ text: "Maestría en Derecho Penal", bold: true, size: 21 }),
        new TextRun({ text: " — Universidad de Buenos Aires · 2022 – Actualidad", size: 21, color: GRAY }),
      ]}),
      new Paragraph({ spacing: { after: 50 }, children: [
        new TextRun({ text: "Profesorado para la Enseñanza Media y Superior en Derecho", bold: true, size: 21 }),
        new TextRun({ text: " — UCA · 2017 – 2018", size: 21, color: GRAY }),
      ]}),
      new Paragraph({ spacing: { after: 50 }, children: [
        new TextRun({ text: "Abogado", bold: true, size: 21 }),
        new TextRun({ text: " — Universidad de Buenos Aires · 2009 – 2014", size: 21, color: GRAY }),
      ]}),

      heading("Competencias"),
      bullet("Redacción de oficios, dictámenes y actuaciones administrativas"),
      bullet("Gestión de expedientes judiciales y administrativos"),
      bullet("Articulación interinstitucional (poder judicial, organismos de niñez y género, municipios)"),
      bullet("Trabajo interdisciplinario con equipos de psicología y trabajo social"),
      bullet("Inglés C2 (Proficient) · Paquete Office"),
    ],
  }],
});

Packer.toBuffer(doc).then((buf) => {
  require("fs").writeFileSync("Pablo_Lalli_CV_Sector_Publico.docx", buf);
  console.log("listo");
});
