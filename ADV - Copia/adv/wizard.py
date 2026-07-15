from formtools.wizard.views import SessionWizardView
from forms import Enderecamento, Partes, Titulo, Fatos, DoDireito, DaTutela, DaInversãoDoOnusDaProva, DanoMaterial, DanoMoral, Pedidos

class PeticaoWizard(FormWizard):
    def get_template(self, step):
        # Define os templates para cada etapa do wizard
        return 'peticao_step{}.html'.format(step)

    def done(self, form_list, **kwargs):
        # Processa os dados do formulário final
        # Retorna um HttpResponseRedirect ou renderiza um template com os resultados
        pass
