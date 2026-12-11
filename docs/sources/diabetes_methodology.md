# Metodología de la serie de diabetes

## Población y unidades

Todos los registros corresponden a adultos de 20 a 79 años a escala mundial. `people_with_diabetes` expresa en personas el total estimado de adultos con diabetes. Los registros históricos representan estimaciones epidemiológicas obtenidas de estudios y modelos. La fila de 2050 contiene una proyección publicada por la IDF. [Fuentes por año](diabetes_sources.md)

`reference_population` expresa en personas la población mundial de 20 a 79 años del año indicado. Representa el denominador demográfico, distinto de la cantidad de participantes de los estudios. En 2019 y 2021 la celda queda vacía porque las cifras documentadas para el proyecto están redondeadas y faltan valores sin ese redondeo verificados. Una celda vacía se interpreta como información ausente. El valor cero representaría una cantidad y tendría un significado distinto. [Portal mundial de la IDF](https://diabetesatlas.org/data-by-location/global/) · [Fuentes por año](diabetes_sources.md)

`year` identifica el año al que corresponde la estimación o proyección. `publication_year` identifica el año de publicación de la edición y `edition` identifica la edición. La estimación para 2024 y la proyección para 2050 proceden de la undécima edición, publicada en 2025. [Undécima edición del Atlas de la IDF](https://diabetesatlas.org/resources/idf-diabetes-atlas-2025/)

## Comparabilidad y prevalencia

Las ediciones del Atlas cambiaron las fuentes disponibles, su selección y los métodos de estimación. Por ejemplo, las ediciones de 2019 y 2021 utilizaron regresión logística para estimar la prevalencia por edad, con los datos y procedimientos disponibles en cada edición. Coincidir en el alcance mundial y el rango de edad permite representar los puntos en un gráfico común. Los cambios metodológicos limitan la comparación directa de sus magnitudes y deben considerarse al interpretar sus diferencias. [Estudio de 2019](https://pubmed.ncbi.nlm.nih.gov/31518657/) · [Métodos de 2021](https://www.ncbi.nlm.nih.gov/books/NBK581939/) · [Notas sobre comparabilidad](https://www.ncbi.nlm.nih.gov/books/NBK618747/)

En 2011, la quinta edición publica una prevalencia mundial del **8,3 %** de la población adulta. El portal vigente publica **8,5 %** de prevalencia estandarizada por edad, que usa una estructura de edades de referencia. Al comunicar estas cifras, cada porcentaje se presenta con su definición y su fuente. El ajuste exploratorio se propone sobre cantidades de personas. [Atlas de la IDF, quinta edición](https://diabetesatlas.org/media/uploads/sites/3/2025/02/IDF-Atlas-5th-Edition.pdf#page=26) · [Portal mundial de la IDF](https://diabetesatlas.org/data-by-location/global/)

## Uso previsto en BioFinance

1. **Ajuste exploratorio.** Usar las filas clasificadas como `historical_epidemiological_estimate` de 2000, 2011, 2019, 2021 y 2024 para explorar la evolución del número estimado de adultos con diabetes.
2. **Validación histórica posterior.** En una prueba separada, ajustar solo con los años 2000, 2011, 2019 y 2021. Reservar 2024 y comparar la estimación del modelo para ese año con la estimación histórica publicada por la IDF.
3. **Contraste externo posterior.** Conservar 2050 como `external_projection` y excluirlo de cualquier entrenamiento. Comparar la proyección de BioFinance para 2050 con la proyección publicada por la IDF como contraste entre dos métodos de proyección. [Proyección de la IDF](https://pubmed.ncbi.nlm.nih.gov/41412135/)

El uso de la serie es educativo y exploratorio. Las estimaciones del Atlas y las que genere BioFinance deben presentarse con su procedencia y sus limitaciones.
