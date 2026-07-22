import { defineStore } from 'pinia'

export const useQueryStore = defineStore('query', {
  state: () => ({
    identifierSetId: localStorage.getItem('currentIdentifierSetId')
  }),

  actions: {
    setIdentifierSetId(id) {
      this.identifierSetId = id
      if (id) {
        localStorage.setItem('currentIdentifierSetId', id)
      } else {
        localStorage.removeItem('currentIdentifierSetId')
      }
    },

    clear() {
      this.identifierSetId = null
      localStorage.removeItem('currentIdentifierSetId')
      localStorage.removeItem('rdfGraphData')
      localStorage.removeItem('isFromQueryStep')
    }
  }
})
