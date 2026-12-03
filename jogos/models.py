from django.db import models


class Jogo(models.Model):
    nome = models.CharField(max_length=200)
    plataforma = models.CharField(max_length=100)
    ano = models.IntegerField()
    nota = models.IntegerField(default=0)
    zerado = models.BooleanField(default=False)

    def __str__(self):
        return self.nome
